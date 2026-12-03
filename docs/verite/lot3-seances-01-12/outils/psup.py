import json,sys,urllib.request,urllib.parse
U="https://data.enseignementsup-recherche.gouv.fr/api/explore/v2.1/catalog/datasets/fr-esr-parcoursup/records"
for w in sys.argv[1:]:
    q=urllib.parse.urlencode({"where":w,"limit":20,"select":"session,cod_aff_form,g_ea_lib_vx,ville_etab,lib_for_voe_ins,capa_fin,voe_tot,taux_acces_ens,prop_tot,acc_tot,contrat_etab,fili"})
    d=json.load(urllib.request.urlopen(U+"?"+q,timeout=60))
    print("##",w, d.get("total_count"))
    for r in d["results"]: print("  ",r)
