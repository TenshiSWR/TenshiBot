import pywikibot
import regex
from time import sleep
from tools.misc import log_error
from tools.summaries import EDIT_FAIL_EDITCONFLICT_SUMMARY, EDIT_FAIL_PROTECTED_SUMMARY, EDIT_FAIL_WTF_SUMMARY, TASK13_SUMMARY
from tqdm import tqdm

# Due to the nature of this task, regexes contain material licensed under CC-BY-SA 4.0 and the GFDL
# from https://en.wikipedia.org/wiki/Wikipedia:Linter/Signature_submissions
regexes = {
    # Misnested tags
    r"insource:/\<center\>\<small\>''Ichthus'' is the newsletter of Christianity/":[[r"""(<div style="background-color:#FFF;"><div style="font-size: 120%;">\n.*?)<big>'''\n(.*?)'''<\/big>\n(.*?)<center>(.*?)<\/center>\n<\/div>\n<\/div>""", r"\1\2\3{{center|1=\4}}</div>\n"],
                                                                                    [r"""<center>(<small>''Ichthus'' is published by.*?</small>)</center>""", r"""{{center|1=\1}}"""],
                                                                                    [r"""<center>(This depiction of the Crucifixion[^\n]*?)\n *<\/center>""", r"""{{center|1=\1}}"""],
                                                                                    [r"""<center>(<small>''Ichthus'' is the newsletter of Christianity[^\n<>]*?<\/small>)<\/center>""", r"""{{center|1=\1}}"""]],

    # Stripped tags
    r"insource:/[6-9] June 2014 \(UTC\)\<\/div>\<\!\-\-Template:Afc decline\-\->\<\/div>/":[[r"""(<div.*?File:AFC-Logo_Decline\.svg.*?,\s(?:[6-9]|1[0-9]|2[0-9]|30)\sJune\s2014\s\(UTC\))<\/div>(<!--Template:Afc decline)""", r"""\1\2"""]],
    r"insource:/\d{2} June 2014 \(UTC\)\<\/div>\<\!\-\-Template:Afc decline\-\->\<\/div>/":[[r"""(<div.*?File:AFC-Logo_Decline\.svg.*?,\s(?:[6-9]|1[0-9]|2[0-9]|30)\sJune\s2014\s\(UTC\))<\/div>(<!--Template:Afc decline)""", r"""\1\2"""]],

    # Missing end tags
    r"insource:/\|\<font color\=\"[a-z]*\"\>\'[\' A-Za-z0-9\!]*.\|-/":[[r"""(^\|[^|\n]*?style="[^|\n]*?height: 1\.1em;)(" \|)<font color="([a-z]+)">""", r"""\1 color: \3;\2"""]],
    r"insource:/'''\<span[^\n]*?\[\[User:Sabrebd[^\n]*?\(\[\[User talk:Sabrebd\|talk\]\]\)\<\/span>[^']*?\(UTC\)[^']/":[[r"""('''<span style="font-family:Black Chancery;text:grey 0.3em 0.3em 0.1em;">\[\[User:Sabrebd[^\n]*?\|talk\]\]\)<\/span>)(?!''')([^']*?\(UTC\))(?!''')""", r"""\1'''\2"""]],
    r"insource:/\<div>\<small>\<\/small>\<\/div>[^>]*\|\}\<\!\-\- User:Tigraan\-testbot/":[[]],

    # Obsolete center tags
    r"insource:/featured picture\]\] status\'\'\'\<\/center\>/":[[r"""<center>((?:\[\[Image:Cscr-featured\.svg|'''An image ''edited''|'''An image uploaded by you has been promoted)[^\n]*?)<\/center>""", r"""{{center|1=\1}}"""]],

    # Invalid font tags

}
site = pywikibot.Site()
DEBUG = False

pages, empty = [], []
count, per_regex = {}, {}
bar = tqdm(total=len(regexes.keys()))
for search in regexes.keys():
    while True:
        bar.set_description(search)
        try:
            _ = [page.title() for page in site.search(search)]
            if len(_) <= 1:
                empty.append("{}: 0 results excluding signature submissions page".format(search))
            if DEBUG:
                count[search] = len(_)
                per_regex[search] = _
            pages += _
        except pywikibot.exceptions.APIError:
            sleep(10)
            continue
        else:
            bar.update(1)
            break

bar.close()
pages = list(set(pages))

for text in empty:
    print(text)

if "Wikipedia:Linter/Signature submissions" in pages:
    pages.pop(pages.index("Wikipedia:Linter/Signature submissions"))

i, total = 0, len(pages)
for page in pages:
    i += 1
    if not DEBUG:
        print("Signature submissions: {} ({}/{})".format(page, i, total))
    else:
        for _ in regexes.keys():
            if page in per_regex[_]:
                _ = _[9:40]
                break
        print("Signature submissions: {} ({}/{} | {})".format(page, i, total, _))
    page = pywikibot.Page(site, page)
    text = page.text
    old_text = text
    for _ in regexes.values():
        for find, replace in _:
            if not regex.search(r"<(?:nowiki|syntaxhighlight)>(?:(?!(?:<\/(?:nowiki|syntaxhighlight)>)).)*"+find+r"(?:(?!(?:<(?:nowiki|syntaxhighlight)>)).)*<\/(?:nowiki|syntaxhighlight)>", text, flags=regex.DOTALL|regex.MULTILINE):
                #print(find+" | "+replace)
                text = regex.sub(find, replace, text, flags=regex.DOTALL|regex.MULTILINE)
    if old_text == text:
        continue
    page.text = text
    #pywikibot.showDiff(old_text, text, context=3)
    try:
        page.save(summary=TASK13_SUMMARY, minor=True, tags=["fixed lint errors"], force=True)
    except pywikibot.exceptions.EditConflictError:
        log_error(EDIT_FAIL_EDITCONFLICT_SUMMARY.format(page.title()), 13, soft=True)
    except pywikibot.exceptions.LockedPageError:
        log_error(EDIT_FAIL_PROTECTED_SUMMARY.format(page.title()), 13, soft=True)
    except pywikibot.exceptions.OtherPageSaveError:
        log_error(EDIT_FAIL_WTF_SUMMARY.format(page.title()), 13, soft=True)
