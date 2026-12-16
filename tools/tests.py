from regex import escape
import unittest


class Lintfix(unittest.TestCase):
    def divider(self):
        print("====================================================================================================")

    def test_autorun_config_conflict(self):
        from tools.lintfix_wikis import wikis_config
        for wiki, config in wikis_config.items():
            with self.subTest(wiki):
                if config[1]:
                    self.assertFalse(config[3])

    def test_bogus_file_options(self):
        from tasks.linterrors.bogus_file_options import fix_bogus_file_options
        self.divider()
        examples = {"| |":"|]]",
                    "|200pxpx|":"|200px|",
                    "|thumbs|":"|thumb|",
                    "|tumb|":"|thumb|"}
        for example, result in examples.items():
            with self.subTest(example):
                _ = fix_bogus_file_options("Example", "[[File:Example.jpg"+example+"]]")
                print("I: {} | O: {}".format("[[File:Example.jpg"+example.replace("\n", "\\n")+"]]", _.replace("\n", "\\n")))
                self.assertRegex(_, escape(result), msg=(result, _))

    def test_italics_misnests(self):
        from tasks.linterrors.italics_misnests import fix_italics_misnests
        self.divider()
        examples = {"<a>''Example</a>''":r"''<a>Example<\/a>''",
                    "''<a>Example''</a>":r"<a>''Example''<\/a>"}
        for example, result in examples.items():
            with self.subTest(example):
                _ = fix_italics_misnests("Example", example)
                print("I: {} | O: {}".format(example.replace("\n", "\\n"), _.replace("\n", "\\n")))
                self.assertRegex(_, result, msg=(result, _))

    def test_misnests(self):
        from tasks.linterrors.misnests import fix_misnests
        self.divider()
        examples = {"<a> <b> <c> </a> </b> </c>":r"<a> <b> <c> <\/c> <\/b> <\/a>"}
        for example, result in examples.items():
            with self.subTest(example):
                _ = fix_misnests("Example", example)
                print("I: {} | O: {}".format(example.replace("\n", "\\n"), _.replace("\n", "\\n")))
                self.assertRegex(_, result, msg=(result, _))

    def test_missing_end_tag(self):
        from tasks.linterrors.missing_end_tag import fix_missing_end_tag
        self.divider()
        examples = {"''Example\n''":r"''Example''",
                    "'''Example\n'''":r"'''Example'''"}
        for example, result in examples.items():
            with self.subTest(example):
                _ = fix_missing_end_tag("Example", example)
                print("I: {} | O: {}".format(example.replace("\n", "\\n"), _.replace("\n", "\\n")))
                self.assertRegex(_, result, msg=(result, _))

    def test_multi_colon_escape(self):
        from tasks.linterrors.multi_colon_escape import fix_multi_colon_escape
        self.assertRegex(fix_multi_colon_escape("Example", "[[::Example]]"), r"\[\[:Example\]\]", msg=(r"\[\[:Example\]\]", fix_multi_colon_escape("Example", "[[::Example]]")))

    def test_multiline_misnests(self):
        from tasks.linterrors.multiline_misnests import fix_multiline_misnests
        self.divider()
        examples = {"<s>Example\nExample</s>":r"<s>Example</s>\n<s>Example<\/s>",
                    "<s>Example\n\n\nExample</s>":r"<s>Example</s>\n\n\n<s>Example<\/s>",
                    """<span style="color: black">Example\nExample\nExample</span>""":r"""<span style="color: black">Example<\/span>\n<span style="color: black">Example<\/span>\n<span style="color: black">Example<\/span>""",
                    "<s>\n*Example\n*Example\n*Example\n</s>":r"\n\*<s>Example<\/s>\n\*<s>Example<\/s>\n\*<s>Example<\/s>\n"}
        for example, result in examples.items():
            with self.subTest(example):
                _ = fix_multiline_misnests("Example", example)
                print("I: {} | O: {}".format(example.replace("\n", "\\n"), _.replace("\n", "\\n")))
                self.assertRegex(_, result, msg=(result, _))

    def test_obsolete_HTML_tags(self):
        from tasks.linterrors.obsolete_HTML_tags import fix_obsolete_HTML_tags
        self.divider()
        examples = {"<center></center>":r"""<div style="text-align: center;"><\/div>""",
                    "{{example|<center></center>}}":r"""\{\{example\|<div style\{\{=\}\}"text-align: center;"><\/div>\}\}""",
                    """{{example|<div style="text-align: center;"></div>}}""":r"""\{\{example\|<div style\{\{=\}\}"text-align: center;"><\/div>\}\}""",
                    """<center>\n{| style="example: example;"\n|}\n</center>""":r"""\{\| style\="example: example; margin: auto;"\n\|\}""",
                    """<center>\n{|\n|}\n</center>""":r"""\{\| style="margin: auto;"\n\|\}""",
                    """<center>\n{| style="example: example"\n|}\n</center>""":r"""\{\| style\="example: example; margin: auto;"\n\|\}""",
                    """<center>\n<gallery>\n</gallery>\n</center>""":r"""<gallery class="center">\n<\/gallery>""",
                    """<center style="example: example"></center>""":r"""<div style="example: example; text-align: center;"><\/div>""",
                    """<center style="example: example;"></center>""":r"""<div style="example: example; text-align: center;"><\/div>"""}
        for example, result in examples.items():
            with self.subTest(example):
                _ = fix_obsolete_HTML_tags("Example", example)
                print("I: {} | O: {}".format(example.replace("\n", "\\n"), _.replace("\n", "\\n")))
                self.assertRegex(_, result, msg=(result, _))

    def test_self_closed_tags(self):
        from tasks.linterrors.self_closed_tags import fix_self_closed_tags
        self.assertRegex(fix_self_closed_tags("Example", "<font>Example<font/>"), r"<font>Example<\/font>", msg=(r"<font>Example<font/>", fix_self_closed_tags("Example", "<font>Example<font/>")))

    def test_tidy_font_bug(self):
        from tasks.linterrors.tidy_font_bug import fix_tidy_font_bug
        self.divider()
        examples = {"<font>[[Example|Example text]]</font>":r"""\[\[Example\|<font>Example text<\/font>\]\]""",
                    "<font>[[Example]]</font>":r"""\[\[Example\|<font>Example<\/font>\]\]""",
                    "<font>[[User:Example|Example text]]</font>":r"""\[\[User:Example\|<font>Example text</font>\]\]""",
                    "<font>[[User:Example]]</font>":r"""\[\[User:Example\|<font>User:Example<\/font>\]\]""",
                    "<font>[[:File:Example.png|Example]]</font>":r"""\[\[:File:Example\.png\|<font>Example<\/font>\]\]""",
                    "<font>[[:File:Example.png]]</font>":r"""\[\[:File:Example\.png\|<font>File:Example\.png<\/font>\]\]"""}
        for example, result in examples.items():
            with self.subTest(example):
                _ = fix_tidy_font_bug("Example", example)
                print("I: {} | O: {}".format(example.replace("\n", "\\n"), _.replace("\n", "\\n")))
                self.assertRegex(_, result, msg=(result, _))

    def test_wikilinks_in_extlinks(self):
        from tasks.linterrors.wikilinks_in_extlinks import fix_wikilinks_in_extlinks
        self.divider()
        examples = {"[https://example.com/ [[Example]]]":r"\[https:\/\/example.com\/ Example\]",
                    "[https://example.com/ Example{{webarchive}}]":r"\[https:\/\/example.com\/ Example\]\{\{webarchive\}\}"}
        for example, result in examples.items():
            with self.subTest(example):
                _ = fix_wikilinks_in_extlinks("Example", example)
                print("I: {} | O: {}".format(example.replace("\n", "\\n"), _.replace("\n", "\\n")))
                self.assertRegex(_, result, msg=(result, _))


if __name__ == "__main__":
    unittest.main()
