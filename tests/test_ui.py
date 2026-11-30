import asyncio

from textual.screen import Screen
from textual.widgets import Button, Input, RichLog, Static

from linux_hub import __version__
from linux_hub import ui


def test_dashboard_opens_independent_section_pages(monkeypatch):
    monkeypatch.setattr(ui, "host_tool_status", lambda backend: ["mock-tool"])

    async def exercise():
        app = ui.LinuxHub()
        async with app.run_test() as pilot:
            await pilot.pause()
            assert isinstance(app.screen, ui.Dashboard)
            assert app.screen.query_one("#open-distros", Button)

            await pilot.click("#open-distros")
            await pilot.pause()
            assert isinstance(app.screen, ui.SectionPage)
            assert app.screen.section == "Distros"
            assert app.screen.query_one("#status", Static)
            assert app.screen.query_one("#distro", Input)
            assert not app.screen.query(RichLog)

            await pilot.click("#back")
            await pilot.pause()
            assert isinstance(app.screen, ui.Dashboard)

            for section in ui.SECTIONS:
                app.push_screen(ui.SectionPage(section))
                await pilot.pause()
                assert isinstance(app.screen, ui.SectionPage)
                assert app.screen.section == section
                assert app.screen.query_one("#status", Static)
                assert not app.screen.query(RichLog)
                app.pop_screen()
                await pilot.pause()

            assert __version__ == "0.3.0"

    asyncio.run(exercise())
