import re
import shutil
from typing import Any
from pathlib import Path
from contextlib import chdir
from utility import EmptyPathLike, svg_parse, svg_dimensions, likely_full_svg, tempdir
from utility import expect_ex, image_format, program
from gvdot import Dot, ShowException
from gvdot import _core, force_ascii_svg_show

class _MockIPython:

    displayed : list[tuple[str,Any]]

    def __init__(self):
        self.displayed = []

    def take(self):
        result = self.displayed
        self.displayed = []
        return result

    def display(self, *args, **kwargs):
        match args, kwargs:
            case (tuple((str(),Any)),), {}:
                self.displayed.append(args[0])
            case (dict(),), {'raw':True}:
                self.displayed.append(("AsciiSVG", args[0]["image/svg+xml"]))

    def display_old(self, content:tuple[str,Any]):
        assert type(content) is tuple
        self.displayed.append(content)

    def Markdown(self, data:str):
        assert type(data) is str
        return "Markdown", data

    def SVG(self, data:str|bytes):
        if type(data) is bytes:
            data = data.decode()
        return "SVG", data

    def Image(self, data:bytes):
        assert type(data) is bytes
        return "Image", data

    def Code(self, data:bytes, language:str):
        assert type(data) is str
        assert language == "graphviz"
        return "Code", data

    def __enter__(self):
        self.old_display = _core.display
        self.old_Markdown = _core.Markdown
        self.old_SVG = _core.SVG
        self.old_Image = _core.Image
        self.old_Code = _core.Code
        _core.display = self.display
        _core.Markdown = self.Markdown
        _core.SVG = self.SVG
        _core.Image = self.Image
        _core.Code = self.Code
        return self

    def __exit__(self, exc_type, exc, tb):
        _core.display = self.old_display
        _core.Markdown = self.old_Markdown
        _core.SVG = self.old_SVG
        _core.Image = self.old_Image
        _core.Code = self.old_Code
        return False


class _NoIPython:

    def __enter__(self):
        self.old_display = _core.display
        self.old_Markdown = _core.Markdown
        self.old_SVG = _core.SVG
        self.old_Image = _core.Image
        self.old_Code = _core.Code
        _core.display = None
        _core.Markdown = None
        _core.SVG = None
        _core.Image = None
        _core.Code = None
        return self

    def __exit__(self, exc_type, exc, tb):
        _core.display = self.old_display
        _core.Markdown = self.old_Markdown
        _core.SVG = self.old_SVG
        _core.Image = self.old_Image
        _core.Code = self.old_Code
        return False


def test_show():
    """
    When IPython is installed, method show() should display Markdown, SVG, and
    Image objects.  It should pass through program names and timeouts to the
    underlying to_rendered() methods.  It should set the size graph attribute
    through the command line if requested.

    When IPython is not installed, method show() should raise an explanatory
    exception.
    """
    with _MockIPython() as mock:

        #
        # We want a tall graph for the size= check at the end.
        #
        dot = Dot().graph(fontsize=32)
        dot.edge("a","b").edge("b","c").edge("c","d")

        dot.show_source()
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "Code"
        assert "graph" in displayed[0][1]

        dot.show(format="svG")
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "SVG"
        assert svg_parse(displayed[0][1]) and likely_full_svg(displayed[0][1])

        dot.show(format="svg:svg")
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "SVG"
        assert svg_parse(displayed[0][1]) and likely_full_svg(displayed[0][1])

        dot.show(format="svg_inline")
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "SVG"
        assert svg_parse(displayed[0][1])
        assert not likely_full_svg(displayed[0][1])

        dot.show(format="png")
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "Image"
        assert image_format(displayed[0][1]) == "PNG"

        ex = expect_ex(ShowException, lambda: dot.show(
            program="doesnotexist", format="svg"))
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "Markdown"
        assert "could not be invoked" in displayed[0][1]
        assert "could not complete" in str(ex)

        expect_ex(ShowException, lambda: dot.show(
            program="doesnotexist", format="png"))
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "Markdown"
        assert "could not be invoked" in displayed[0][1]

        expect_ex(ShowException,lambda: dot.show(
            format="svg", program=program("dotsleep"), timeout=0.01))
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "Markdown"
        assert "timed out" in displayed[0][1]

        expect_ex(ShowException,lambda: dot.show(
            format="png", program=program("dotsleep"), timeout=0.01))
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "Markdown"
        assert "timed out" in displayed[0][1]

        expect_ex(ShowException,lambda: dot.show(
            format="svg", program=program("doterror")))
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "Markdown"
        assert "exited with status" in displayed[0][1]

        expect_ex(ShowException,lambda: dot.show(
            format="png", program=program("doterror")))
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "Markdown"
        assert "exited with status" in displayed[0][1]

        dot.show(format="SVG", size="1, 1")
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "SVG"
        _, height, unit = svg_dimensions(svg_parse(displayed[0][1]))
        assert height == 72 and unit == 'pt'

    with _NoIPython():
        try:
            Dot().show()
            assert False
        except RuntimeError as ex:
            assert re.search("IPython.*install", str(ex))
        try:
            Dot().show_source()
            assert False
        except RuntimeError as ex:
            assert re.search("IPython.*install", str(ex))


def test_show_ascii_svg():
    """
    All SVG characters should be ASCII if show_ascii_svg is enabled.  If not
    enabled, non-ASCII characters should be present if part of the graph.
    """
    with _MockIPython() as mock:

        dot = Dot()
        dot.node(1,label="&epsilon;")

        dot.show(format="svg")
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "SVG"
        assert chr(949) in displayed[0][1]

        try:
            force_ascii_svg_show(True)
            dot.show(format="svg")
            displayed = mock.take()
            assert len(displayed) == 1
            assert displayed[0][0] == "AsciiSVG"
            assert all(ord(c) < 128 for c in displayed[0][1])
        finally:
            force_ascii_svg_show(False)

        dot.show(format="svg")
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "SVG"
        assert chr(949) in displayed[0][1]


def test_pathlike():
    """
    The program argument to show() can be a path-like object.  show() failure
    handling paths should work when program is a path-like object.
    """
    pathstr = shutil.which('dot')
    assert pathstr
    pathdot = Path(pathstr)

    pathdne   = program("doesnotexist")
    pathsleep = program("dotsleep")
    patherror = program("doterror")

    with _MockIPython() as mock:
        dot = Dot().graph(fontsize=32)
        dot.edge("a","b").edge("b","c").edge("c","d")

        dot.show(program=pathdot, format="svg")
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "SVG"
        assert svg_parse(displayed[0][1]) and likely_full_svg(displayed[0][1])

        ex = expect_ex(ShowException, lambda: dot.show(
            program=pathdne, format="svg"))
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "Markdown"
        assert "could not be invoked" in displayed[0][1]
        assert "could not complete" in str(ex)

        expect_ex(ShowException,lambda: dot.show(
            program=pathsleep, timeout=0.01))
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "Markdown"
        assert "timed out" in displayed[0][1]

        expect_ex(ShowException,lambda: dot.show(
            program=patherror))
        displayed = mock.take()
        assert len(displayed) == 1
        assert displayed[0][0] == "Markdown"
        assert "exited with status" in displayed[0][1]

    with _NoIPython():
        try:
            Dot().show(program=pathdot)
            assert False
        except RuntimeError as ex:
            assert re.search("IPython.*install", str(ex))


def test_dot_relative():
    """
    Directory "." should cause program to be interpreted relative to ".".
    """
    dotecho = Path(program("dotecho")).name
    with _MockIPython() as mock, chdir(tempdir()):
        dot = Dot().node("x")
        dot.show(dotecho,directory=".")
        dot.show(Path(dotecho),directory=Path("."))
        expect_ex(ShowException, lambda: (
            dot.show("neato",directory=".")))
        expect_ex(ShowException, lambda: (
            dot.show(Path("neato"),directory=Path("."))))



def test_empty_segments():
    """
    Program and directory must both be non-empty.
    """
    with _MockIPython() as mock:
        dot = Dot().node("x")
        for program, directory in (
            ("",tempdir()),
            ("dot",""),
            (EmptyPathLike(),tempdir()),
            ("dot",EmptyPathLike()),
        ):
            expect_ex(ValueError, lambda: dot.show(
                program=program, directory=directory),
                moreinfo=lambda: repr((program,directory)))
