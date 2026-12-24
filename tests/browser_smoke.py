"""Run once a Chromium runtime is available: pip install playwright; playwright install chromium.
Start ui/out at localhost:3000 before running.
"""
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as p:
    b=p.chromium.launch(**({"executable_path":os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}))
    for width,height in [(1440,900),(390,844)]:
        page=b.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(os.environ.get('PAPER_UI_URL','http://localhost:3000'))
        page.get_by_role('heading',name='DEMO-TREND').wait_for()
        page.get_by_label('Scenario').select_option('unaffordable')
        page.get_by_role('heading',name='DEMO-UNAFFORDABLE').wait_for()
        page.get_by_role('navigation',name='Workspace pages').get_by_role('link',name='Performance',exact=True).click()
        page.get_by_text('70',exact=True).first.wait_for()
        page.get_by_role('navigation',name='Workspace pages').get_by_role('link',name='Paper agents',exact=True).click()
        page.get_by_role('button',name='Risk gate',exact=True).first.click()
        assert page.get_by_role('heading',name='Risk gate').count()>0
        page.get_by_role('navigation',name='Workspace pages').get_by_role('link',name='Paper ledger',exact=True).click()
        page.get_by_role('button',name='fills',exact=True).click()
        assert page.get_by_text('No fills; abstention is valid.').is_visible()
        page.get_by_label('Replay position').fill('0')
        assert page.get_by_text('1 / 76',exact=True).is_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 2')
        assert not errors,errors
        print(f'PASS {width}×{height}');page.close()
    b.close()
