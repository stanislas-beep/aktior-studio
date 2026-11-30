"""Tests sans réseau : métadonnées, contrôle technique, déroulé complet du moteur de publication (Airtable simulé)."""
import json, pathlib, sys, unittest, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from distribution import metadonnees, qc, publier
from distribution.etat import T_VIDEOS, T_PUBLIS

RACINE = pathlib.Path(__file__).resolve().parent.parent
SB = json.loads((RACINE / "studio/storyboards/gm-pagesjaunes-1.json").read_text())
VIDEO = pathlib.Path("/tmp/pj.mp4"); RAPPORT = json.loads(pathlib.Path("/tmp/pj-rapport.json").read_text()) if pathlib.Path("/tmp/pj-rapport.json").exists() else {}

class FausseBase:
    def __init__(self, videos, pil): self.t = {T_VIDEOS: videos, T_PUBLIS: []}; self.pil = pil; self.simulation = True; self.n = 0
    def pilotage(self): return self.pil
    def lister(self, table, formule=None):
        rs = self.t[table]
        if table == T_VIDEOS and formule and "Finalisée" in formule and "OR(" not in formule: rs = [r for r in rs if r["fields"]["Statut"] == "Finalisée"]
        if table == T_VIDEOS and formule and "Programmée" in formule: rs = [r for r in rs if r["fields"]["Statut"] in ("Programmée", "Publiée")]
        return rs
    def maj(self, table, rid, champs):
        for r in self.t[table]:
            if r["id"] == rid: r["fields"].update(champs)
    def creer(self, table, champs): self.n += 1; self.t[table].append({"id": f"rec{self.n}", "fields": dict(champs)})

def video(**kw):
    f = {"Slug": "gm-pagesjaunes-1", "Statut": "Finalisée", "Storyboard JSON": json.dumps(SB), "Rapport technique": json.dumps(RAPPORT),
         "Fichier vidéo": str(VIDEO), "Date de publication": "2026-12-05T06:30:00.000Z", "Vérification": "OK", "DA": "OK"}
    f.update(kw); return {"id": "recV1", "fields": f}

PIL = {"mode": "Validation humaine", "pause": False, "plateformes": ["youtube", "instagram", "tiktok", "x"],
       "youtube_audite": False, "tiktok_audite": False, "creneaux": {"x": 15}}

@unittest.skipUnless(VIDEO.exists(), "vidéo de test absente (rendre gm-pagesjaunes-1 d abord)")
class Tests(unittest.TestCase):
    def test_metadonnees_differentes_et_dans_les_limites(self):
        m = metadonnees.generer(SB, "gm-pagesjaunes-1")
        textes = [m["youtube"]["description"], m["instagram"]["legende"], m["tiktok"]["legende"], m["x"]["texte"]]
        self.assertEqual(len(set(textes)), 4)
        self.assertLessEqual(len(m["youtube"]["titre"]), 100)
        self.assertIn("utm_source=x", m["x"]["texte"])
        self.assertIn("pas un conseil", m["instagram"]["legende"])

    def test_qc_video_reelle(self):
        ok, err, fiche = qc.controler(VIDEO, ["youtube", "instagram", "tiktok", "x"], RAPPORT)
        self.assertTrue(ok, err); self.assertEqual((fiche["largeur"], fiche["hauteur"]), (1080, 1920))

    def test_qc_bloque_un_rapport_sans_source(self):
        ok, err, _ = qc.controler(VIDEO, ["x"], {**RAPPORT, "sources": []})
        self.assertFalse(ok)

    def test_validation_humaine_obligatoire(self):
        b = FausseBase([video()], PIL)
        publier.preparer(b, PIL, dt.datetime(2026, 12, 4, tzinfo=dt.timezone.utc), "/tmp")
        self.assertEqual(b.t[T_PUBLIS], [])          # pas de case cochée : rien ne part

    def test_deroule_complet_en_simulation(self):
        b = FausseBase([video(**{"Validé par Stanislas": True})], PIL)
        now = dt.datetime(2026, 12, 4, 7, tzinfo=dt.timezone.utc)
        self.assertEqual(publier.preparer(b, PIL, now, "/tmp"), [])
        self.assertEqual(len(b.t[T_PUBLIS]), 4)
        publier.executer(b, PIL, now, "/tmp")       # la veille : seul X part (Typefully programme à l'heure)
        st = {r["fields"]["Plateforme"]: r["fields"]["Statut"] for r in b.t[T_PUBLIS]}
        self.assertEqual(st["x"], "Programmée"); self.assertEqual(st["youtube"], "Planifiée")
        publier.executer(b, PIL, dt.datetime(2026, 12, 5, 6, 31, tzinfo=dt.timezone.utc), "/tmp")
        st = {r["fields"]["Plateforme"]: r["fields"]["Statut"] for r in b.t[T_PUBLIS]}
        self.assertTrue(all(s in ("Publiée", "Programmée") for s in st.values()), st)
        self.assertFalse(any(r["fields"].get("Confirmée") for r in b.t[T_PUBLIS]))   # jamais « publiée » sans confirmation

    def test_suspension(self):
        b = FausseBase([video(**{"Validé par Stanislas": True, "Suspendre": True})], PIL)
        publier.preparer(b, PIL, dt.datetime(2026, 12, 4, tzinfo=dt.timezone.utc), "/tmp")
        self.assertEqual(b.t[T_PUBLIS], [])

    def test_mode_autonome_exige_verif_et_da(self):
        pil = {**PIL, "mode": "Autonome"}
        b = FausseBase([video(DA="À reprendre")], pil)
        publier.preparer(b, pil, dt.datetime(2026, 12, 4, tzinfo=dt.timezone.utc), "/tmp")
        self.assertEqual(b.t[T_PUBLIS], [])

if __name__ == "__main__": unittest.main()
