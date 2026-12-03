from tasks.linterrors.bogus_file_options import fix_bogus_file_options
from tasks.linterrors.italics_misnests import fix_italics_misnests
from tasks.linterrors.misnests import fix_misnests
from tasks.linterrors.missing_end_tag import fix_missing_end_tag
from tasks.linterrors.multi_colon_escape import fix_multi_colon_escape
from tasks.linterrors.multiline_misnests import fix_multiline_misnests
from tasks.linterrors.obsolete_HTML_tags import fix_obsolete_HTML_tags
from tasks.linterrors.self_closed_tags import fix_self_closed_tags
from tasks.linterrors.tidy_font_bug import fix_tidy_font_bug
from tasks.linterrors.wikilinks_in_extlinks import fix_wikilinks_in_extlinks

projects = {"incubator":["Special:Permalink/7019591#TenshiBot", "1"],
            "wikisource:mul": ["Special:Permalink/1356970#Request for bot flag", "1"],
            "wikisource:sv":["Special:Permalink/631220#Request for bot flag", "1"],
            "wikisource:fr":["Wikisource:Scriptorium/Août 2026#Demande de statut de bot pour TenshiBot", "1"],
            "wikisource:ru":["Викитека:Заявки на изменение прав#Статус бота / Bot status", "1"],
            "wikisource:de":["Special:Permalink/5091794#Request for bot flag", "1"]}

custom_function_to_summary = {
    "fix_bogus_file_options":{"commons":["Commons:Bots/Requests/TenshiBot", "1"],
                              "wikibooks:en":["Wikibooks:Requests for permissions/TenshiBot", "1"]},
    "fix_italics_misnests":{"wikipedia:en":["Wikipedia:Bots/Requests for approval/TenshiBot 6", "6"]},
    "fix_misnests":{"commons":["Commons:Bots/Requests/TenshiBot", "1"],
                    "wikipedia:en":["Wikipedia:Bots/Requests for approval/TenshiBot 6", "6"]},
    "fix_missing_end_tag":{"wikipedia:en":["Wikipedia:Bots/Requests for approval/TenshiBot 12", "12"]},
    "fix_multiline_misnests":{"commons":["Commons:Bots/Requests/TenshiBot", "1"],
                              "wikipedia:en":["Wikipedia:Bots/Requests for approval/TenshiBot 6", "6"]},
    "fix_obsolete_HTML_tags":{"commons":["Commons:Bots/Requests/TenshiBot", "1"],
                              "wikibooks:en":["Wikibooks:Requests for permissions/TenshiBot", "1"]}
}

DEFAULT_LINT_CONFIG = {"bogus-image-options": [fix_bogus_file_options],
                       "missing-end-tag": [fix_missing_end_tag],
                       "multi-colon-escape": [fix_multi_colon_escape],
                       "obsolete-tag": [fix_obsolete_HTML_tags],
                       "misnested-tag": [fix_misnests, fix_multiline_misnests],
                       "tidy-font-bug": [fix_tidy_font_bug]}

# Lint errors, manual, exclusion compliance, autorun
wikis_config = {"wikipedia:en":[{"missing-end-tag": [fix_missing_end_tag],
                                 "misnested-tag": [fix_italics_misnests, fix_misnests, fix_multiline_misnests]}, False, True, True, "6+12"],
                "incubator":[DEFAULT_LINT_CONFIG, False, False, False, "1"],
                "wikisource:sv":[DEFAULT_LINT_CONFIG, False, False, True, "1"],
                "commons":[{"bogus-image-options": [fix_bogus_file_options],
                            "misnested-tag": [fix_misnests, fix_multiline_misnests],
                            "obsolete-tag": [fix_obsolete_HTML_tags]}, False, False, False, "1"],
                "wikibooks:en":[{"bogus-image-options": [fix_bogus_file_options],
                                 "obsolete-tag": [fix_obsolete_HTML_tags]}, False, False, True, "1"],
                "wikisource:mul":[DEFAULT_LINT_CONFIG, False, False, True, "1"],
                "wikisource:fr":[DEFAULT_LINT_CONFIG, False, False, True, "1"],
                "wikisource:ru":[DEFAULT_LINT_CONFIG, False, False, True, "1"],
                "wikisource:de":[DEFAULT_LINT_CONFIG, False, False, True, "1"]}

ignored_pages = [r"\/Assessment\/.*\/\d{4}", r".*\/Archived nominations\/.*", r".*Deletion sorting.*", r".*\/Failed log\/.*", r".*\/Featured log\/.*", r".*Featured picture candidates\/.*-\d{4}", r".*\/Log\/.*", r"Peer review\/", r"Commons:Deletion requests\/Archive\/\d{4}\/\d{2}\/\d{2}", r"User:COIBot", r"Wikisource:Main Page\/Interlingua", r"Wn\/", r"\/[a-z]{2,3}$"]