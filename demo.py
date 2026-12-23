"""Same source for the before (main) and after (branch) runs."""
import dataclasses
from decimal import Decimal

import reflex as rx


@dataclasses.dataclass
class User:
    name: str
    age: int


class S(rx.State):
    rows: list[dict[str, int | str]] = [
        {"id": 1, "name": "Ada"},
        {"id": 2, "name": "Linus"},
        {"id": 3, "name": "Grace"},
    ]
    selected: list[dict[str, int | str]] = [{"name": "Ada", "id": 1}]
    cells: list[tuple[int, int]] = [(0, 1), (2, 2)]
    users: list[User] = [User("ada", 36), User("linus", 54)]
    six: float = 6.0
    one: float = 1.0
    tenth: float = 0.1
    dneg: Decimal = Decimal(-7)
    dtwo: Decimal = Decimal(2)
    log: list[str] = []

    @rx.event
    def toggle(self, row: dict[str, int | str]):
        if row in self.selected:
            self.selected.remove(row)
        else:
            self.selected.append(row)

    @rx.event
    def touched(self, info: dict):
        self.log.append(str(info))


def attempt(label, build, expected):
    try:
        out = rx.code(build())
    except Exception as e:  # noqa: BLE001
        out = rx.code(f"{type(e).__name__}: {e}", color_scheme="red", white_space="pre-wrap")
    return rx.table.row(
        rx.table.cell(rx.code(label)), rx.table.cell(rx.code(expected, color_scheme="green")), rx.table.cell(out)
    )


def table(title, *rows):
    return rx.container(
        rx.heading(title, size="5", margin_bottom="1em"),
        rx.table.root(
            rx.table.header(rx.table.row(*[rx.table.column_header_cell(h) for h in ("Expression", "Python", "Browser")])),
            rx.table.body(*rows),
        ),
        size="3",
    )


def contains():
    return rx.box(
        table(
            "list Var .contains()",
            attempt("cells.contains((2, 2))", lambda: S.cells.contains((2, 2)).to_string(), "true"),
            attempt("cells.contains((9, 9))", lambda: S.cells.contains((9, 9)).to_string(), "false"),
            attempt('rows.contains({"name": "Ada", "id": 1})', lambda: S.rows.contains({"name": "Ada", "id": 1}).to_string(), "true"),
        ),
        rx.container(
            rx.text("Click to select. State.selected has ", S.selected.length(), " row(s)."),
            rx.foreach(
                S.rows,
                lambda row: rx.button(
                    row["name"],
                    rx.cond(S.selected.contains(row), " (selected)", ""),
                    variant=rx.cond(S.selected.contains(row), "solid", "outline"),
                    on_click=S.toggle(row),
                    margin="0.5em",
                ),
            ),
            size="3",
        ),
    )


def pluck():
    return table(
        "list Var .pluck()",
        attempt('users.pluck("name")[0].upper()', lambda: S.users.pluck("name")[0].upper(), "ADA"),
        attempt('users.pluck("age")[0] + 1', lambda: S.users.pluck("age")[0] + 1, "37"),
        attempt('foreach(users.pluck("name"), title)', lambda: rx.foreach(S.users.pluck("name"), lambda n: rx.text(n.title())), "Ada Linus"),
    )


def floordiv():
    return table(
        "Number Var //",
        attempt("6.0 // 0.1", lambda: S.six // S.tenth, "59"),
        attempt("1.0 // 0.1", lambda: S.one // S.tenth, "9"),
        attempt("Decimal(-7) // Decimal(2)", lambda: S.dneg // S.dtwo, "-3"),
        attempt("(x // y) * y + x % y  for x=-7, y=2 (Decimal)", lambda: (S.dneg // S.dtwo) * S.dtwo + S.dneg % S.dtwo, "-7"),
    )


def touch():
    try:
        pad = rx.box(
            "touch here", id="pad", height="160px", width="320px", background="var(--accent-4)",
            on_touch_start=S.touched, on_touch_end=S.touched,
        )
    except Exception as e:  # noqa: BLE001
        pad = rx.code(f"{type(e).__name__}: {e}", color_scheme="red", white_space="pre-wrap")
    return rx.container(rx.heading("Touch events", size="5"), pad, touch_example() if touch_example else rx.fragment(), rx.foreach(S.log, lambda l: rx.text(rx.code(l))), size="3")


try:
    class TouchState(rx.State):
        start_x: float = 0
        message: str = "Swipe here on a touch screen"
    
        @rx.event
        def handle_start(self, info: rx.event.TouchEventInfo):
            self.start_x = info["changed_touches"][0]["client_x"]
    
        @rx.event
        def handle_end(self, info: rx.event.TouchEventInfo):
            distance = info["changed_touches"][0]["client_x"] - self.start_x
            self.message = "Swiped right" if distance > 0 else "Swiped left"
    
    
    def touch_example():
        return rx.box(
            TouchState.message,
            on_touch_start=TouchState.handle_start,
            on_touch_end=TouchState.handle_end,
            touch_action="pan-y",
            padding="2em",
            border="1px solid var(--gray-6)",
        )
    
except Exception:
    touch_example = None


app = rx.App()
for f in (contains, pluck, floordiv, touch):
    app.add_page(f, route=f"/{f.__name__}")
