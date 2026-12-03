import json,sys,urllib.request,urllib.parse
U="https://data.enseignementsup-recherche.gouv.fr/api/explore/v2.1/catalog/datasets/fr-esr-insersup/records"
SEL="uo_lib,type_diplome_long,libelle_diplome,regime_inscription,promo,nb_sortants_12,nb_poursuivants_12,nb_sortants_en_emploi_sal_fr_12,tx_sortants_en_emploi_sal_fr_6,tx_sortants_en_emploi_sal_fr_12,tx_sortants_en_emploi_sal_fr_18,exception_12"
for w in sys.argv[1:]:
    q=urllib.parse.urlencode({"where":w+' and genre="ensemble" and nationalite="ensemble" and obtention_diplome="diplômé"',"limit":20,"select":SEL})
    d=json.load(urllib.request.urlopen(U+"?"+q,timeout=60))
    print("##",w,d.get("total_count"))
    for r in d["results"]: print("  ",r)
