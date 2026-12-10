import base64
import io
import json
import shutil
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from pathlib import Path

from docx import Document
from PIL import Image

from app import codex_stage, extract, export_doc, to_pdf, validate_report


def encoded(raw):
    return base64.b64encode(raw).decode("ascii")


def doc_bytes():
    d=Document()
    p=d.add_paragraph()
    p.add_run("业务核对：").bold=True
    p.add_run("核对数据。")
    # Verify source table content is recognized and untouched.
    d.add_table(rows=1,cols=1).cell(0,0).text="表格保留"
    out=io.BytesIO()
    d.save(out)
    return out.getvalue()


class TestWorkbench(unittest.TestCase):
    def test_sample_report(self):
        root=Path(__file__).resolve().parents[1]/"examples"
        data=extract("cv.txt",(root/"demo-resume.txt").read_bytes())
        report=json.loads((root/"demo-analysis.json").read_text())
        ids={b["id"] for b in data["blocks"]}
        self.assertEqual(75,sum(x["points"] for x in validate_report(report,ids)["scores"].values()))
        report["requirements"][0]["evidence"]=["404"]
        with self.assertRaises(ValueError):
            validate_report(report,ids)

    def test_original_and_format(self):
        source=doc_bytes()
        original=extract("sample.docx",source)
        b=original["blocks"]
        b[0].update(text="业务核对：逐项核对数据。",status="confirmed",basis="原文")
        b[1]["status"]="reference"
        output=export_doc({"mode":"original","original":encoded(source),"blocks":b})
        d=Document(io.BytesIO(output))
        self.assertTrue(d.paragraphs[0].runs[0].bold)
        self.assertEqual(d.paragraphs[0].text,"业务核对：逐项核对数据。")
        self.assertEqual(d.tables[0].cell(0,0).text,"表格保留")
        b.reverse()
        with self.assertRaises(ValueError):
            export_doc({"mode":"original","original":encoded(source),"blocks":b})

    def test_unconfirmed_not_exported(self):
        with self.assertRaises(ValueError):
            export_doc({"mode":"flow","blocks":[{"id":"1","text":"尚未完成","status":"pending"}]})
        with self.assertRaises(ValueError):
            export_doc({"mode":"flow","blocks":[{"id":"1","text":"没有依据","status":"confirmed"}]})

    def test_photo_anchor(self):
        png=io.BytesIO()
        Image.new("RGB",(100,150),"#95a583").save(png,format="PNG")
        blocks=[{"id":"0","text":"Candidate A","status":"reference"},{"id":"1","text":"Reconciled loan data.","status":"reference"}]
        result=export_doc({"mode":"flow","blocks":blocks,"photo":encoded(png.getvalue())})
        d=Document(io.BytesIO(result))
        self.assertEqual(d.tables[0].cell(0,0).text,"Candidate A")
        self.assertTrue(d.tables[0].cell(0,1).paragraphs[0]._p.xpath(".//w:drawing"))
        self.assertEqual(d.paragraphs[0].text,"Reconciled loan data.")

    def test_codex_adapter_uses_ephemeral_read_only(self):
        def fake(args, **kwargs):
            self.assertIn("--ephemeral",args)
            self.assertIn("read-only",args)
            self.assertIn("--search",args)
            self.assertIn("Synthetic fixture",kwargs["input"])
            Path(args[args.index("--output-last-message")+1]).write_text('{"requirements":[]}',encoding="utf-8")
            return SimpleNamespace(returncode=0)
        with patch("app.shutil.which",return_value="/bin/codex"), patch("app.subprocess.run",side_effect=fake):
            self.assertEqual({"requirements":[]},codex_stage("analysis","Synthetic fixture"))

    def test_codex_adapter_default_and_model_override(self):
        calls=[]
        def fake(args, **kwargs):
            calls.append(args)
            Path(args[args.index("--output-last-message")+1]).write_text('{"requirements":[]}',encoding="utf-8")
            return SimpleNamespace(returncode=0,stderr="")
        with patch("app.shutil.which",return_value="/bin/codex"), patch("app.subprocess.run",side_effect=fake):
            codex_stage("analysis","Synthetic fixture")
            codex_stage("analysis","Synthetic fixture","gpt-5.1_custom")
        self.assertNotIn("-m",calls[0])
        self.assertEqual(["-m","gpt-5.1_custom"],calls[1][calls[1].index("exec")+1:calls[1].index("exec")+3])

    def test_codex_adapter_sanitizes_unsupported_model_error(self):
        def fake(args, **kwargs):
            return SimpleNamespace(returncode=1,stderr="model_not_found: secret server detail")
        with patch("app.shutil.which",return_value="/bin/codex"), patch("app.subprocess.run",side_effect=fake):
            with self.assertRaisesRegex(ValueError,"Codex 模型不可用") as error:
                codex_stage("analysis","Synthetic fixture","missing-model")
        self.assertNotIn("secret server detail",str(error.exception))

    def test_codex_model_rejects_whitespace(self):
        with patch("app.shutil.which",return_value="/bin/codex"):
            with self.assertRaisesRegex(ValueError,"模型标识无效"):
                codex_stage("analysis","Synthetic fixture","gpt 5")

    @unittest.skipUnless(shutil.which("soffice"),"LibreOffice unavailable")
    def test_actual_pdf(self):
        pdf,n=to_pdf(doc_bytes())
        self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertEqual(n,1)

if __name__=="__main__": unittest.main()
