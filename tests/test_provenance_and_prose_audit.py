"""
Selbsttests für die Qualitätssicherungs-Routinen aus AP 0:
  - `table_renderer.py` (`write_run_manifest`, `prov_val`, `prov_calc`, `render_keras_vs_pytorch_table`)
  - `provenance_auditor.py` (exakte `@prov`-Prüfung, `VALUE_MISMATCH`, `MISSING_PROVENANCE`,
    `BROKEN_PROVENANCE_REF` & Berichtsheft-Schreibung)
  - `prose_auditor.py` (AST-Prüfung auf Phantom-Parameter wie `apathy_sem_factor`, Superlativ-Ersatz,
    Roh-Brier-Warnung & `protektiv`-Dissonanz)
"""

import json
import tempfile
import unittest
from pathlib import Path

from deepsupport.evaluation.prose_auditor import audit_prose_file, collect_known_code_symbols
from deepsupport.evaluation.provenance_auditor import (
    append_findings_to_ledger,
    audit_markdown_file,
    parse_localized_number,
)
from deepsupport.evaluation.table_renderer import (
    prov_calc,
    prov_val,
    render_keras_vs_pytorch_table,
    write_run_manifest,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class TestProvenanceAndProseAudit(unittest.TestCase):

    def test_prov_val_and_provenance_auditor_pass_and_detect_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            metrics_p = root / "outputs" / "metrics" / "demo.json"
            metrics_p.parent.mkdir(parents=True, exist_ok=True)
            metrics_p.write_text(
                json.dumps({
                    "roc_auc": 0.8742,
                    "brier_skill_score": 0.3125,
                    "nnt": None,
                    "sub": {"drop_a": 0.2760, "drop_b": 0.3153},
                }),
                encoding="utf-8",
            )
            write_run_manifest(root / "outputs", run_id="unit_test_run", n_students=500, project_root=PROJECT_ROOT)

            c_auc = prov_val(metrics_p, "roc_auc", decimals=4, bold=True, project_root=root)
            c_null = prov_val(metrics_p, "nnt", decimals=1, project_root=root)
            c_arr = prov_calc(
                "(b - a) * 100",
                {"a": (metrics_p, "sub.drop_a"), "b": (metrics_p, "sub.drop_b")},
                decimals=2,
                signed=True,
                suffix=" pp",
                project_root=root,
            )

            clean_md = root / "clean_report.md"
            clean_md.write_text(
                f"# Sauberer Bericht\n\nAUC beträgt {c_auc}, NNT ist {c_null} und ARR beträgt {c_arr}.\n",
                encoding="utf-8",
            )
            findings_clean = audit_markdown_file(clean_md, project_root=root)
            self.assertEqual(findings_clean, [])

            # Defekter Bericht: 1x Zahl manipuliert, 1x ohne @prov, 1x kaputter Key
            bad_md = root / "bad_report.md"
            bad_md.write_text(
                "# Fehlerhafter Bericht\n\n"
                "Manipulierte Zahl: **0,9123**<!-- @prov: outputs/metrics/demo.json :: roc_auc -->.\n"
                "Unbelegte Zahl im Text: 0,7654 ohne Ausweis.\n"
                "Kaputter Key: 0,5000<!-- @prov: outputs/metrics/demo.json :: gibt_es_nicht -->.\n",
                encoding="utf-8",
            )
            findings_bad = audit_markdown_file(bad_md, project_root=root)
            types = {f.finding_type for f in findings_bad}
            self.assertIn("VALUE_MISMATCH", types)
            self.assertIn("MISSING_PROVENANCE", types)
            self.assertIn("BROKEN_PROVENANCE_REF", types)

            ledger = root / "ledger.md"
            ledger.write_text("| Nr | Datum | Ort | Text | Quelle | Typ | Aktion | Status |\n|---|---|---|---|---|---|---|---|\n<!-- AUDIT_LEDGER_ROWS_END -->\n", encoding="utf-8")
            written = append_findings_to_ledger(findings_bad, ledger)
            self.assertEqual(written, 3)
            self.assertIn("VALUE_MISMATCH", ledger.read_text(encoding="utf-8"))

    def test_keras_vs_pytorch_table_renderer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            k_p = root / "keras.json"
            t_p = root / "torch.json"
            k_p.write_text(json.dumps({"roc_auc": 0.8510, "brier_skill_score": 0.2800}), encoding="utf-8")
            t_p.write_text(json.dumps({"roc_auc": 0.8540, "brier_skill_score": 0.2860}), encoding="utf-8")

            tbl = render_keras_vs_pytorch_table(
                [{"label": "Semester GRU", "keras_json": k_p, "torch_json": t_p, "primary_key": "roc_auc"}],
                project_root=root,
            )
            md_p = root / "parity.md"
            md_p.write_text("# Parität\n\n" + tbl + "\n", encoding="utf-8")
            self.assertEqual(audit_markdown_file(md_p, project_root=root), [])

    def test_prose_auditor_catches_phantom_params_hype_and_dissonance(self):
        symbols = collect_known_code_symbols(PROJECT_ROOT)
        self.assertIn("apathy_threshold", symbols)
        self.assertNotIn("apathy_sem_factor", symbols)

        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "prose_check.md"
            md.write_text(
                "# Synthetischer Simulator-Test\n\n"
                "Ein brillanter Quantensprung durch `apathy_sem_factor` (echt wäre `apathy_threshold`).\n"
                "Die Maßnahme wirkt klar protektiv mit HR = 1,0092.\n"
                "Die Kalibrierung verbessert sich wegen niedrigerem Brier Score deutlich.\n",
                encoding="utf-8",
            )
            findings = audit_prose_file(md, project_root=PROJECT_ROOT, known_symbols=symbols, fix_clear_superlatives=True)
            cats = {f.category for f in findings}
            self.assertIn("UNKNOWN_CODE_IDENTIFIER", cats)
            self.assertIn("HYPE_SUPERLATIVE", cats)
            self.assertIn("TEXT_NUMBER_DISSONANCE", cats)

            fixed_txt = md.read_text(encoding="utf-8")
            self.assertNotIn("Quantensprung", fixed_txt)
            self.assertIn("deutlicher Unterschied", fixed_txt)

    def test_untagged_empirical_integers_and_n_test_are_flagged(self):
        """Stellt sicher, dass unbelegte Fallzahlen wie `$N_{\\text{test}}=7721$` oder `3937` erkannt werden."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            j_p = root / "outputs" / "metrics" / "counts.json"
            j_p.parent.mkdir(parents=True, exist_ok=True)
            j_p.write_text(json.dumps({"n_test": 6918, "rescued_n": 3937}), encoding="utf-8")

            # 1. Sauber ausgewiesene Integer bestehen
            ok_md = root / "ok_int.md"
            ok_md.write_text(
                "# Integer-Prüfung (2026)\n\n"
                f"Testkohorte $N_{{\\text{{test}}}} = $ {prov_val(j_p, 'n_test', decimals=0, thousand_sep=False, project_root=root)} "
                f"mit {prov_val(j_p, 'rescued_n', decimals=0, thousand_sep=False, project_root=root)} Geretteten (100 % erfasst).\n",
                encoding="utf-8",
            )
            self.assertEqual(audit_markdown_file(ok_md, project_root=root), [])

            # 2. Unbelegtes $N_{\text{test}}=7721$ und nacktes 3937 müssen als MISSING_PROVENANCE auffallen
            bad_int_md = root / "bad_int.md"
            bad_int_md.write_text(
                "# Widersprüchliche Fallzahl\n\n"
                "| Strategie | Referenz ($N_{\\text{test}}=7721$) |\n"
                "| :--- | ---: |\n"
                "| Gerettete Personen | 3937 |\n",
                encoding="utf-8",
            )
            findings = audit_markdown_file(bad_int_md, project_root=root)
            raw_nums = {f.text_value_raw for f in findings if f.finding_type == "MISSING_PROVENANCE"}
            self.assertIn("7721", raw_nums)
            self.assertIn("3937", raw_nums)

    def test_four_digit_german_thousand_separator_vs_english_decimal(self):
        """
        AP 12.4: Vierstellige deutsche Tausenderzahlen wie `6.918` oder `3.937` müssen im deutschen
        `decimal_comma=True`-Kontext als Ganzzahlen (`6918.0`, 0 Dezimalstellen) geparst werden,
        während englische Dokumente (`_EN.md`, `decimal_comma=False`) `6.918` als Dezimalzahl und
        `6,918` als Tausenderzahl lesen.
        """
        val_de, dec_de = parse_localized_number("6.918", decimal_comma=True)
        self.assertEqual((val_de, dec_de), (6918.0, 0))
        val_de_dec, dec_de_dec = parse_localized_number("6,918", decimal_comma=True)
        self.assertEqual((val_de_dec, dec_de_dec), (6.918, 3))

        val_en_dec, dec_en_dec = parse_localized_number("6.918", decimal_comma=False)
        self.assertEqual((val_en_dec, dec_en_dec), (6.918, 3))
        val_en_int, dec_en_int = parse_localized_number("6,918", decimal_comma=False)
        self.assertEqual((val_en_int, dec_en_int), (6918.0, 0))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            j_p = root / "outputs" / "metrics" / "counts4.json"
            j_p.parent.mkdir(parents=True, exist_ok=True)
            j_p.write_text(json.dumps({"n_test": 6918, "rr": 0.7843}), encoding="utf-8")

            de_md = root / "bericht_de.md"
            de_md.write_text(
                "# Deutscher Bericht\n\n"
                "RR beträgt **0,7843**<!-- @prov: outputs/metrics/counts4.json :: rr --> bei "
                "$N_{\\text{test}} = $ **6.918**<!-- @prov: outputs/metrics/counts4.json :: n_test --> Personen.\n",
                encoding="utf-8",
            )
            self.assertEqual(audit_markdown_file(de_md, project_root=root), [])

            en_md = root / "SUMMARY_EN.md"
            en_md.write_text(
                "# English Summary\n\n"
                "RR is **0.7843**<!-- @prov: outputs/metrics/counts4.json :: rr --> across "
                "$N_{\\text{test}} = $ **6,918**<!-- @prov: outputs/metrics/counts4.json :: n_test --> students.\n",
                encoding="utf-8",
            )
            self.assertEqual(audit_markdown_file(en_md, project_root=root), [])


if __name__ == "__main__":
    unittest.main()
