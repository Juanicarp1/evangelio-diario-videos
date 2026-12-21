import asyncio
from playwright.async_api import async_playwright
VIEWS = ['inicio', 'leer', 'juegos', 'planes', 'buscar', 'mi-biblia', 'comunidad']
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(locale='es-AR', viewport={'width': 390, 'height': 844}, device_scale_factor=2)
        await pg.goto('http://127.0.0.1:8765/index.html', wait_until='load'); await pg.wait_for_timeout(2500)
        for v in VIEWS:
            await pg.evaluate(f'location.hash="{v}"'); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f'{v}.png')
        await b.close()
asyncio.run(main())
