import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(locale='es-AR', viewport={'width': 390, 'height': 844}, device_scale_factor=2)
        await pg.goto('http://127.0.0.1:8765/index.html#juegos', wait_until='load'); await pg.wait_for_timeout(2500)
        await pg.get_by_text('En el principio').first.click(); await pg.wait_for_timeout(1500)
        await pg.screenshot(path='juego.png')
        await pg.evaluate('location.hash="buscar"'); await pg.wait_for_timeout(1200)
        inp = pg.locator('input[type=search], input').first
        await inp.fill('gracia'); await inp.press('Enter'); await pg.wait_for_timeout(1500)
        await pg.screenshot(path='busqueda.png')
        await b.close()
asyncio.run(main())
