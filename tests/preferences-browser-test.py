"""Exercise both source and deployment in Chromium. Storage and fetch are fixtures.

Native navigation and fullscreen are not required by this test; the fullscreen
request is stubbed explicitly, and new documents receive the stored values.
"""
from pathlib import Path
from base64 import b64encode
from playwright.sync_api import sync_playwright
import json
import re

cs = Path(__file__).resolve().parents[3]
prefix = 'base3-global-chatbot:test:global:'
keys = ['resizable_overlay', 'resizable_modal', 'resizable_docked', 'remember_last_mode', 'reopen_overlay', 'reopen_docked']
modes = ['overlay', 'modal', 'docked', 'cover', 'fullscreen']

def data(source):
	return 'data:text/javascript;base64,' + b64encode(source.encode()).decode()

def fixture(copy, storage):
	launcher = cs / ('dev/GlobalChatbotLauncher/src' if copy == 'dev' else 'assets/globalchatbotlauncher')
	dropdown = cs / ('dev/ModularDropdown/src' if copy == 'dev' else 'assets/modulardropdown')
	imports = {}
	for root, name in [(launcher, 'globalchatbotlauncher'), (dropdown, 'modulardropdown')]:
		for file in root.rglob('*.js'):
			source = re.sub(r"(['\"])(\.{1,2}/[^'\"\n]+\.js)(?:\?build=[a-z0-9-]+)?\1", lambda m: m[1] + 'test/' + ('modulardropdown/' + m[2].split('modulardropdown/', 1)[1] if 'modulardropdown/' in m[2] else name + '/' + (file.parent / m[2]).resolve().relative_to(root).as_posix()) + m[1], file.read_text())
			imports['test/' + name + '/' + file.relative_to(root).as_posix()] = data(source)
	css = (launcher / 'styles/globalchatbotlauncher.css').read_text().replace('@import url("../../modulardropdown/styles/modulardropdown.css");', (dropdown / 'styles/modulardropdown.css').read_text())
	attrs = ' '.join('data-mode-' + mode + '-label="' + mode + '" data-mode-' + mode + '-enabled="0"' for mode in modes)
	attrs += ' ' + ' '.join('data-preference-' + key.replace('_', '-') + '-label="' + key + '"' for key in keys)
	return '<meta charset="utf-8"><style>' + css + '</style><script type="importmap">' + json.dumps({'imports': imports}) + '</script><script>window.testStorage=' + json.dumps(storage) + ''';for(const name of ['localStorage','sessionStorage']){const values=testStorage[name];Object.defineProperty(window,name,{value:{getItem:k=>Object.hasOwn(values,k)?values[k]:null,setItem:(k,v)=>values[k]=String(v),removeItem:k=>delete values[k]}})};window.fetch=async()=>({ok:true,text:async()=>'<div id="chat">Chat content</div>'});HTMLElement.prototype.requestFullscreen=()=>Promise.resolve();</script><div hidden data-base3-global-chatbot-launcher data-ajax-url="/chat" data-button-label="Chat" data-close-label="Close" data-resize-label="Resize" data-mode-menu-label="Mode" data-preferences-label="Preferences" data-config-group="test" data-config-name="global" ''' + attrs + '></div><script type="module">import "test/globalchatbotlauncher/index.js";</script>'

def presentation_storage(storage):
	# The existing resize observer can save dimensions asynchronously.
	return {name: {key: value for key, value in values.items() if not key.startswith(prefix+'size:')} for name, values in storage.items()}

def run(browser, copy, width):
	errors = []
	def load(storage):
		page = browser.new_page(viewport={'width':width,'height':800})
		page.on('pageerror',lambda e:errors.append(str(e)))
		page.set_default_timeout(5000)
		page.set_content(fixture(copy,storage))
		page.locator('#base3-chatbot-fab').wait_for(state='attached')
		return page
	page = load({'localStorage':{},'sessionStorage':{}})
	page.locator('#base3-chatbot-fab').click()
	panel = page.locator('#base3-chatbot-panel')
	trigger = page.locator('#base3-chatbot-mode-menu')
	menu = page.locator('#base3-chatbot-mode-dropdown')
	page.locator('#chat').wait_for()
	trigger.click()
	assert menu.is_visible() and menu.locator('[data-chatbot-mode]').count() == 5
	assert menu.locator('input:checked').count() == 6
	toggle = menu.locator('#base3-chatbot-preferences-toggle')
	preferences = menu.locator('#base3-chatbot-preferences')
	assert toggle.get_attribute('aria-controls') == 'base3-chatbot-preferences'
	assert preferences.get_attribute('aria-labelledby') == 'base3-chatbot-preferences-toggle'
	assert toggle.get_attribute('aria-expanded') == 'false' and not preferences.is_visible()
	assert menu.locator('input:visible').count() == 0
	compact_height = menu.bounding_box()['height']
	before = page.evaluate('testStorage')
	# Tab order excludes all collapsed controls and includes the disclosure button.
	trigger.focus()
	for mode in modes:
		page.keyboard.press('Tab')
		assert menu.locator('[data-chatbot-mode='+mode+']').evaluate('(e)=>e===document.activeElement')
	page.keyboard.press('Tab')
	assert toggle.evaluate('(e)=>e===document.activeElement')
	page.keyboard.press('Enter')
	assert menu.is_visible() and preferences.is_visible() and toggle.get_attribute('aria-expanded') == 'true'
	assert menu.locator('input:visible').count() == 6
	assert menu.bounding_box()['height'] > compact_height
	page.keyboard.press('Tab')
	assert menu.locator('[name=resizable_overlay]').evaluate('(e)=>e===document.activeElement')
	page.keyboard.press('Shift+Tab')
	assert toggle.evaluate('(e)=>e===document.activeElement')
	page.keyboard.press('Space')
	assert not preferences.is_visible() and toggle.get_attribute('aria-expanded') == 'false'
	assert menu.bounding_box()['height'] == compact_height
	assert presentation_storage(page.evaluate('testStorage')) == presentation_storage(before)
	assert menu.locator('[data-chatbot-mode][aria-pressed=true]').get_attribute('data-chatbot-mode') == 'overlay'
	for mode in ['modal','docked','cover','fullscreen','overlay']:
		menu.locator('[data-chatbot-mode='+mode+']').click()
		assert panel.get_attribute('data-mode') == mode and not menu.is_visible()
		assert page.locator('#chat').count() == 1
		trigger.click()
		assert menu.locator('[data-chatbot-mode][aria-pressed=true]').get_attribute('data-chatbot-mode') == mode
		bounds, box = panel.bounding_box(), menu.bounding_box()
		assert box and bounds and box['x'] >= max(0,bounds['x'])-1 and box['y'] >= max(0,bounds['y'])-1, (mode, bounds, box)
		assert box['x']+box['width'] <= min(width,bounds['x']+bounds['width'])+1, (mode,bounds,box)
		assert box['y']+box['height'] <= min(800,bounds['y']+bounds['height'])+1, (mode,bounds,box)
		assert toggle.get_attribute('aria-expanded') == 'false' and not preferences.is_visible()
		toggle.click()
		assert preferences.is_visible()
		box = menu.bounding_box()
		assert box['y']+box['height'] <= min(800,bounds['y']+bounds['height'])+1, (mode,bounds,box)
		assert box['x']+box['width'] <= min(width,bounds['x']+bounds['width'])+1, (mode,bounds,box)
	page.keyboard.press('Escape')
	assert panel.is_visible() and not menu.is_visible() and trigger.evaluate('(e)=>e===document.activeElement')
	trigger.click()
	assert not preferences.is_visible() and toggle.get_attribute('aria-expanded') == 'false'
	toggle.click()
	menu.locator('[name=resizable_overlay]').uncheck()
	assert 'is-resizable' not in panel.get_attribute('class')
	menu.locator('[name=remember_last_mode]').uncheck()
	menu.locator('[name=reopen_overlay]').uncheck()
	stored = page.evaluate('testStorage')
	assert prefix+'open-mode' not in stored['sessionStorage'] and prefix+'last-mode' not in stored['localStorage']
	assert json.loads(stored['localStorage'][prefix+'preferences'])['reopen_overlay'] is False
	toggle.click()
	assert not preferences.is_visible()
	toggle.click()
	assert not menu.locator('[name=reopen_overlay]').is_checked()
	assert presentation_storage(page.evaluate('testStorage')) == presentation_storage(stored)
	page.close()
	page = load(stored)
	panel = page.locator('#base3-chatbot-panel')
	assert not panel.is_visible()
	page.locator('#base3-chatbot-fab').click()
	assert panel.get_attribute('data-mode') == 'overlay' and 'is-resizable' not in panel.get_attribute('class')
	page.locator('#base3-chatbot-mode-menu').click()
	menu = page.locator('#base3-chatbot-mode-dropdown')
	assert not menu.locator('#base3-chatbot-preferences').is_visible()
	menu.locator('#base3-chatbot-preferences-toggle').click()
	assert not menu.locator('[name=reopen_overlay]').is_checked()
	menu.locator('[data-chatbot-mode=docked]').click()
	assert page.evaluate('testStorage.sessionStorage')[prefix+'open-mode'] == 'docked'
	stored = page.evaluate('testStorage')
	page.close()
	page = load(stored)
	assert page.locator('#base3-chatbot-panel').get_attribute('data-mode') == 'docked'
	page.locator('#base3-chatbot-mode-menu').click()
	page.locator('#base3-chatbot-preferences-toggle').click()
	page.locator('[name=reopen_docked]').uncheck()
	assert prefix+'open-mode' not in page.evaluate('testStorage.sessionStorage')
	page.locator('#base3-chatbot-close').click()
	assert not page.locator('#base3-chatbot-panel').is_visible()
	assert not errors, errors
	page.close()
	print('PASS',copy,width,flush=True)

with sync_playwright() as playwright:
	browser = playwright.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
	for copy in ['dev','assets']:
		for width in [1440,440]:
			run(browser,copy,width)
	browser.close()
