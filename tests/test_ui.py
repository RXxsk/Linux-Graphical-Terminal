import asyncio

from textual.containers import Grid
from textual.widgets import Input, Label

from linux_hub import __version__
from linux_hub import ui


def test_classic_ui_mounts_and_sections_configure(monkeypatch):
    # Keep the smoke test isolated from host package managers and real distros.
    monkeypatch.setattr(ui, "host_tool_status", lambda backend: ["mock-tool"])

    async def exercise():
        app = ui.LinuxHub()
        async with app.run_test() as pilot:
            await pilot.pause()
            assert app.query_one("#section_title", Label)
            assert app.query_one("#actions", Grid)
            assert app.query_one("#primary", Input)

            for section in ui.SECTIONS:
                app.configure_section(section)
                assert app.section == section
                assert app.query_one("#section_title", Label)

            assert __version__ == "0.2.0"

    asyncio.run(exercise())
