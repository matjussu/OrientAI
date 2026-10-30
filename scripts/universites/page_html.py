"""Lecture d'une page HTML en structure simple, avec la seule bibliothèque standard.

Le venv du dépôt n'a ni bs4 ni lxml (mesure du 22/10 : ModuleNotFoundError), et ajouter une dépendance est une décision
de stack : on reste sur html.parser. Seul le contenu de <main> est lu ; en-tête, pied, navigation, scripts sont ignorés.

Structure rendue :
- titre : texte du h1 ;
- caracteristiques : paires (h5, dd) du bloc « caracteristiques » (TYPO3 de Dauphine), valeurs coupées sur <br> ;
- sections : une par h2 (et h3 sous h2 rattachés au h2 courant), avec leur texte, leurs puces et leurs liens ;
- liens : tous les liens de <main> (href absolu, texte).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from html import unescape
from html.parser import HTMLParser
from urllib.parse import urljoin

IGNORES = {"script", "style", "noscript", "svg", "header", "footer", "nav", "template"}
BLOCS = {"p", "li", "div", "br", "tr", "dd", "dt", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "section"}


def propre(t: str) -> str:
    return re.sub(r"\s+", " ", unescape(t).replace("\xa0", " ")).strip()


@dataclass
class Section:
    titre: str
    niveau: int
    texte: list[str] = field(default_factory=list)
    puces: list[str] = field(default_factory=list)
    liens: list[tuple[str, str]] = field(default_factory=list)
    sous_titres: list[str] = field(default_factory=list)

    def plein_texte(self) -> str:
        return " ".join(self.texte)


@dataclass
class PageLue:
    url: str
    titre: str = ""
    caracteristiques: dict[str, list[str]] = field(default_factory=dict)
    sections: list[Section] = field(default_factory=list)
    liens: list[tuple[str, str]] = field(default_factory=list)

    def section(self, motif: str) -> Section | None:
        rx = re.compile(motif, re.I)
        return next((s for s in self.sections if rx.search(s.titre)), None)

    def texte_complet(self) -> str:
        return " ".join(s.titre + " " + s.plein_texte() for s in self.sections)


class _Lecteur(HTMLParser):
    def __init__(self, url: str):
        super().__init__(convert_charrefs=True)
        self.p = PageLue(url)
        self.ign = 0
        self.dans_main = 0
        self.tampon: list[str] = []
        self.titre_en_cours: int | None = None
        self.titre_buf: list[str] = []
        self.lien: tuple[str, list[str]] | None = None
        self.li = 0
        self.li_buf: list[str] = []
        self.carac_h5: str | None = None
        self.carac_dd: list[str] | None = None
        self.carac_mode: str | None = None
        self.courante = Section("", 0)
        self.p.sections.append(self.courante)

    def _vider(self):
        t = propre("".join(self.tampon))
        if t:
            self.courante.texte.append(t)
        self.tampon = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main":
            self.dans_main += 1
        if not self.dans_main:
            return
        if tag in IGNORES:
            self.ign += 1
        if self.ign:
            return
        classe = a.get("class") or ""
        if tag in BLOCS:
            self._vider()
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.titre_en_cours = int(tag[1])
            self.titre_buf = []
            if "caracteristiques-h5" in classe:
                self.carac_mode = "h5"
        if tag == "p" and "caracteristiques-dd" in classe:
            self.carac_mode = "dd"
            self.carac_dd = [""]
        if tag == "br" and self.carac_mode == "dd" and self.carac_dd is not None:
            self.carac_dd.append("")
        if tag == "br" and self.titre_en_cours:
            self.titre_buf.append(" ")
        if tag == "li":
            self.li += 1
            self.li_buf = []
        if tag == "a" and a.get("href"):
            self.lien = (urljoin(self.p.url, a["href"]), [])

    def handle_endtag(self, tag):
        if tag == "main":
            self._vider()
            self.dans_main -= 1
            return
        if not self.dans_main:
            return
        if tag in IGNORES:
            self.ign = max(0, self.ign - 1)
            return
        if self.ign:
            return
        if tag == "a" and self.lien:
            href, buf = self.lien
            lien = (href, propre("".join(buf)))
            self.p.liens.append(lien)
            self.courante.liens.append(lien)
            self.lien = None
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self.titre_en_cours:
            t = propre("".join(self.titre_buf))
            n = self.titre_en_cours
            self.titre_en_cours = None
            if self.carac_mode == "h5":
                self.carac_h5 = t
                self.carac_mode = None
            elif n == 1:
                self.p.titre = t
            elif n == 2:
                self._vider()
                self.courante = Section(t, 2)
                self.p.sections.append(self.courante)
            elif t:
                self.courante.sous_titres.append(t)
                self.courante.texte.append(t)
            self.tampon = []
            return
        if tag == "p" and self.carac_mode == "dd":
            vals = [propre(v) for v in (self.carac_dd or []) if propre(v)]
            if self.carac_h5:
                self.p.caracteristiques[self.carac_h5] = vals
            self.carac_mode, self.carac_dd, self.carac_h5 = None, None, None
            self.tampon = []
            return
        if tag == "li" and self.li:
            t = propre("".join(self.li_buf))
            if t:
                self.courante.puces.append(t)
            self.li -= 1
        if tag in BLOCS:
            self._vider()

    def handle_data(self, data):
        if not self.dans_main or self.ign:
            return
        if self.titre_en_cours:
            self.titre_buf.append(data)
        elif self.carac_mode == "dd" and self.carac_dd is not None:
            self.carac_dd[-1] += data
            return
        else:
            self.tampon.append(data)
        if self.lien:
            self.lien[1].append(data)
        if self.li:
            self.li_buf.append(data)


def lire_page(html: str, url: str) -> PageLue:
    lecteur = _Lecteur(url)
    lecteur.feed(html)
    lecteur.close()
    lecteur._vider()
    return lecteur.p
