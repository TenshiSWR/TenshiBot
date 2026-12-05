import pywikibot
from regex import escape, search
from tools.lintfix_wikis import *
from tools.misc import get_database, LintfixModuleError, log_error, NoChange, queryandclose
from tools.queries import get_lint_errors, get_lint_errors_page
from tools.summaries import EDIT_FAIL_EDITCONFLICT_SUMMARY, EDIT_FAIL_PROTECTED_SUMMARY, EDIT_FAIL_WTF_SUMMARY

lint_list = []
#count = {page:0 for page in ignored_pages}
#params = {}
functions = ["fix_bogus_file_options", "fix_italics_misnests", "fix_misnests", "fix_missing_end_tag", "fix_multi_colon_escape", "fix_multiline_misnests", "fix_obsolete_HTML_tags", "fix_self_closed_tags", "fix_tidy_font_bug", "fix_wikilinks_in_extlinks"]
_ = [[str(key) for key in function.keys()] for function in custom_function_to_summary.values()]
__ = []
for ___ in _:
    [__.append(____) for ____ in ___]  # ___ _ _____ _____ _____ ___ ______ _
all_projects = sorted(list(projects.keys())+list(set(__)))
function_to_summary = {}
for function in functions:
    function_to_summary[function] = {}
    for project in all_projects:
        try:
            function_to_summary[function][project] = projects[project]
        except KeyError:
            try:
                function_to_summary[function][project] = custom_function_to_summary[function][project]
            except KeyError:
                pass


def lintfix(site_name: str = "wikipedia:en"):
    global ignored_pages, lint_list
    errors_to_fixes = wikis_config[site_name][0]
    site = pywikibot.Site(site_name)
    MANUAL = wikis_config[site_name][1]
    IGNORE_EXCLUSION_COMPLIANCE = wikis_config[site_name][2]
    db, cursor = get_database()
    cursor.execute("SELECT * from incubator_testwikis_to_avoid;")
    incubator_testwikis_to_avoid = list(cursor.fetchall())
    db.close()
    ignored_pages += [escape(x[0]) for x in incubator_testwikis_to_avoid]
    ignored_pages = set(ignored_pages)

    # Need to limit memory usage for this somehow, either by writing to a file or limiting how much errors can be processed at once
    # Leaning towards limiting how much errors can be processed since writing to a file would require cleanup afterwards.
    # get_lint_errors would need to accept and return lntfrom
    lint_list = get_lint_errors("%7C".join(errors_to_fixes.keys()), url=site.base_url(""))
    i, total = 0, len(lint_list)
    for page in lint_list:
        i += 1
        print("Lintfix: {} ({}/{})".format(page, i, total))
        text = pywikibot.Page(site, page).text
        if site_name == "incubator" and any((True for x in incubator_testwikis_to_avoid if x[0] in page)):
            print("Page is part of testwiki's to avoid ({}).".format([x for x in incubator_testwikis_to_avoid if x[0] in page][0][0]))
            continue
        changed = False
        tasks = {}
        page_error_types = get_lint_errors_page(page, site.base_url(""))
        try:
            page_error_types = page_error_types["query"]["linterrors"]
        except KeyError:
            continue
        for key in errors_to_fixes.keys():
            if not any([True for x in page_error_types if x["category"] == key]):
                continue
            for fix in errors_to_fixes[key]:
                try:
                    # Each function will return a tuple, text & task number, else they raise an Exception if they won't.
                    # Handling whether the text was changed or not here is easier than writing it again multiple times.
                    new_text, task = fix(page, text), function_to_summary[fix.__name__][site_name]
                    if new_text != text:
                        changed = True
                        tasks[task[0]] = task[1]
                        text = new_text
                    del new_text, task
                except LintfixModuleError as error:
                    log_error(error.args[0]+" ([[:{}]])".format(page), function_to_summary[error.args[1]][site_name][1], site_name=site_name, soft=True)
                except NoChange:
                    pass
        if not changed:
            del text
            continue
        page = pywikibot.Page(site, page)
        tasks = sorted(tasks.items())
        if not "sysop" in site.userinfo["groups"] and (any([page.protection()[page_protection][0] == "sysop" for page_protection in page.protection() if page_protection == "edit"]) or "MediaWiki:" in page.title()):
            log_error(EDIT_FAIL_PROTECTED_SUMMARY.format(page.title()), "+".join([task[1] for task in tasks]), site_name=site_name, soft=True)
            continue
        if MANUAL:
            pywikibot.showDiff(page.text, text)
            q = input("Accept? (Y/N)")
            if q.upper() == "N":
                continue
            elif q.upper() == "L":
                print(site.base_url("wiki/{}".format(page.title())))
                continue
        page.text = text
        if site_name == "wikipedia:en":
            lint_errors = ("[[{}|Task {}]]: Fix [[Wikipedia:Linter|Linter]] errors", "Tasks {}: Fix [[Wikipedia:Linter|Linter]] errors")
            tags = ["fixed lint errors"]
        elif site_name == "wikisource:fr":
            lint_errors = ("[[{}|Tâche {}]]: Corrige une [[Spécial:LintErrors|erreur détectée par Linter]]", "Tâches {}: Corriger une [[Spécial:LintErrors|erreur détectée par Linter]]")
            tags = []
        else:
            lint_errors = ("[[{}|Task {}]]: Fix [[mw:Help:Extension:Linter|Linter]] errors", "Tasks {}: Fix [[mw:Help:Extension:Linter|Linter]] errors")
            tags = []
        if len(tasks) == 1:
            summary = lint_errors[0].format(tasks[0][0], tasks[0][1])
        else:
            summary = lint_errors[1].format("+".join(["[[{}|{}]]".format(link, task) for link, task in tasks]))
        try:
            page.save(summary=summary, minor=True, tags=tags, force=IGNORE_EXCLUSION_COMPLIANCE)
        except pywikibot.exceptions.EditConflictError:
            log_error(EDIT_FAIL_EDITCONFLICT_SUMMARY.format(page.title()), "+".join([task[1] for task in tasks]), site_name=site_name, soft=True)
        except pywikibot.exceptions.LockedPageError:
            log_error(EDIT_FAIL_PROTECTED_SUMMARY.format(page.title()), "+".join([task[1] for task in tasks]), site_name=site_name, soft=True)
        except pywikibot.exceptions.OtherPageSaveError as error:
            if search(r"wminc-error-wiki-exists", error.args):
                incubator_testwikis_to_avoid.append((search(r"W[a-z]\/[^/]+", page.title()).group()))
                queryandclose("INSERT INTO incubator_testwikis_to_avoid(testwiki) VALUES(%(testwiki)s);", {"testwiki":search(r"W[a-z]\/[^/]+", page.title()).group()})
            else:
                log_error(EDIT_FAIL_WTF_SUMMARY.format(page.title()), "+".join([task[1] for task in tasks]), site_name=site_name, soft=True)
        except pywikibot.exceptions.TitleblacklistError as error:
            print("TitleblacklistError: {}".format(error))
        del summary, text


if __name__ == "__main__":
    lintfix("wikipedia:en")
