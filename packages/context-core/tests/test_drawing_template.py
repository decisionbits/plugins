"""The drawings' template inside the package (2.5.0, P136): `context_core.dev_view.drawing_template()` reads
`drawing.html` beside the module when called, never at import, and names the file when it is missing."""
import importlib, pathlib, shutil, sys, tempfile, unittest

CORE = pathlib.Path(__file__).resolve().parents[1]
LIB = CORE.parent.parent / "plugins" / "decisionbits-local" / "lib"   # the package lives inside the plugin since P58
sys.path[:0] = [str(LIB)]

from context_core import dev_view  # noqa: E402


class DrawingTemplate(unittest.TestCase):
    def test_reads_the_template(self):
        text = dev_view.drawing_template()
        self.assertEqual(text, (LIB / "context_core" / "drawing.html").read_text(encoding="utf-8"))
        self.assertIn("__DATOS__", text)

    def test_missing_names_the_file_and_import_still_works(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        try:
            shutil.copytree(LIB / "context_core", tmp / "context_core", ignore=shutil.ignore_patterns("__pycache__"))
            (tmp / "context_core" / "drawing.html").unlink()
            saved = {k: v for k, v in sys.modules.items() if k == "context_core" or k.startswith("context_core.")}
            for k in saved:
                del sys.modules[k]
            sys.path.insert(0, str(tmp))
            try:
                copy = importlib.import_module("context_core.dev_view")   # the import does not read the template
                with self.assertRaises(FileNotFoundError) as e:
                    copy.drawing_template()
                self.assertIn("drawing.html", str(e.exception))
            finally:
                sys.path.remove(str(tmp))
                for k in [k for k in sys.modules if k == "context_core" or k.startswith("context_core.")]:
                    del sys.modules[k]
                sys.modules.update(saved)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
