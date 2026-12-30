import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import gemtext2latex


class TestGemtext2Latex(unittest.TestCase):
    def test_inlined_preamble_and_article_class(self) -> None:
        sample = (
            "# Title\n"
            "\n"
            "Hello world.\n"
            "=> gemini://example.com/ Example\n"
            "* First item\n"
            "> A quote\n"
            "```\n"
            "code()\n"
            "```\n"
        )
        stdout = io.StringIO()
        with patch("sys.stdin", io.StringIO(sample)), redirect_stdout(stdout):
            gemtext2latex.main([])

        output = stdout.getvalue()
        self.assertTrue(output.startswith("\\documentclass{article}\n"))
        self.assertNotIn("mk-plain", output)
        for pkg_line in (
            "\\usepackage[T1]{fontenc}",
            "\\usepackage[osf]{mathpazo}",
            "\\usepackage{parskip}",
            "\\usepackage{enumitem}",
            "\\usepackage[hidelinks,colorlinks=true,linkcolor=blue,urlcolor=blue]{hyperref}",
        ):
            self.assertIn(pkg_line, output)
            self.assertLess(output.index(pkg_line), output.index("\\begin{document}"))
        self.assertIn("\\section*{Title}", output)
        self.assertIn("\\href{gemini://example.com/}{Example}", output)
        self.assertIn("\\end{document}", output)

    def test_custom_docclass_and_top_flags(self) -> None:
        stdout = io.StringIO()
        with (
            patch("sys.stdin", io.StringIO("Hello\n")),
            redirect_stdout(stdout),
        ):
            gemtext2latex.main(
                ["--docclass", "report", "--top", "\\begin{document}"]
            )

        output = stdout.getvalue()
        self.assertTrue(output.startswith("\\documentclass{report}\n"))
        self.assertNotIn("\\usepackage[osf]{mathpazo}", output)
        self.assertIn("\\begin{document}", output)

    def test_texinputs_flag_removed(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr), self.assertRaises(SystemExit) as ctx:
            gemtext2latex.main(["--texinputs"])
        self.assertEqual(ctx.exception.code, 2)

    def test_mk_plain_cls_removed(self) -> None:
        cls_path = Path(gemtext2latex.__file__).parent / "mk-plain.cls"
        self.assertFalse(cls_path.exists())


if __name__ == "__main__":
    unittest.main()
