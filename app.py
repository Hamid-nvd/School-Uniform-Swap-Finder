"""School Uniform Size & Swap Finder - Flet (Python) mobile app."""
import os
import shutil
import uuid

import flet as ft

import db

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")
UPLOADS = os.path.join(ASSETS, "uploads")
os.makedirs(UPLOADS, exist_ok=True)

ITEM_TYPES = ["Shirt", "Trousers", "Blazer", "Skirt", "Sweater"]
SIZES = ["XS", "S", "M", "L", "XL", "Age 6-7", "Age 8-9", "Age 10-11", "Age 12-13", "Age 14-15"]
CONDITIONS = ["Like new", "Good", "Fair"]
GENDERS = ["Boys", "Girls", "Unisex"]

TYPE_COLOR = {"Shirt": ft.Colors.BLUE_400, "Trousers": ft.Colors.INDIGO_400,
              "Blazer": ft.Colors.TEAL_400, "Skirt": ft.Colors.PINK_400,
              "Sweater": ft.Colors.RED_400}
STATUS_COLOR = {"pending": ft.Colors.ORANGE_600, "accepted": ft.Colors.GREEN_600,
                "declined": ft.Colors.RED_600, "cancelled": ft.Colors.GREY_600,
                "available": ft.Colors.GREEN_600, "swapped": ft.Colors.GREY_600}

PRIMARY = ft.Colors.INDIGO_700


def options(values, with_all=False):
    items = (["All"] if with_all else []) + values
    return [ft.dropdown.Option(v) for v in items]


def pill(text, color=ft.Colors.INDIGO_50, text_color=ft.Colors.INDIGO_900):
    return ft.Container(
        content=ft.Text(text, size=11, color=text_color, weight=ft.FontWeight.W_500),
        bgcolor=color, padding=ft.padding.symmetric(horizontal=8, vertical=3), border_radius=20)


def picture(item, size=90):
    """Uniform photo, or a coloured icon box when there is no photo."""
    if item.get("photo"):
        return ft.Image(src=item["photo"], width=size, height=size,
                        fit=ft.ImageFit.COVER, border_radius=ft.border_radius.all(12))
    return ft.Container(
        width=size, height=size, border_radius=12,
        bgcolor=ft.Colors.with_opacity(0.15, TYPE_COLOR.get(item["item_type"], ft.Colors.BLUE_400)),
        content=ft.Icon(ft.Icons.CHECKROOM, size=size * 0.5,
                        color=TYPE_COLOR.get(item["item_type"], ft.Colors.BLUE_400)),
        alignment=ft.alignment.center)


def card(content):
    return ft.Container(
        content=content, bgcolor=ft.Colors.WHITE, padding=12, border_radius=16,
        shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.with_opacity(0.12, ft.Colors.BLACK),
                            offset=ft.Offset(0, 3)))


def main(page: ft.Page):
    page.title = "Uniform Swap Finder"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.INDIGO)
    page.bgcolor = ft.Colors.GREY_100
    page.padding = 0
    page.window.width = 400
    page.window.height = 780

    state = {"user": None, "tab": 0, "q": "", "size": "All", "type": "All"}
    body = ft.Container(expand=True, padding=12)
    picker = ft.FilePicker()
    page.overlay.append(picker)

    def toast(message, ok=True):
        page.open(ft.SnackBar(ft.Text(message),
                              bgcolor=ft.Colors.GREEN_700 if ok else ft.Colors.RED_700))

    # ================= LOGIN / SIGN UP =================
    def show_auth(mode="login"):
        page.clean()
        page.appbar = None
        page.navigation_bar = None

        name = ft.TextField(label="Full name", prefix_icon=ft.Icons.PERSON, border_radius=12)
        phone = ft.TextField(label="Phone number", prefix_icon=ft.Icons.PHONE, border_radius=12)
        username = ft.TextField(label="Username", prefix_icon=ft.Icons.ALTERNATE_EMAIL, border_radius=12)
        password = ft.TextField(label="Password", prefix_icon=ft.Icons.LOCK, password=True,
                                can_reveal_password=True, border_radius=12)

        def submit(e):
            if mode == "signup":
                if not (name.value and phone.value and username.value and password.value):
                    return toast("Please fill in all fields.", False)
                if len(password.value) < 4:
                    return toast("Password must be at least 4 characters.", False)
                ok, msg = db.create_user(name.value.strip(), username.value.strip().lower(),
                                         password.value, phone.value.strip())
                toast(msg, ok)
                if ok:
                    show_auth("login")
            else:
                user = db.check_login(username.value.strip().lower(), password.value)
                if user:
                    state["user"] = user
                    show_app()
                else:
                    toast("Wrong username or password.", False)

        header = ft.Container(
            height=230, alignment=ft.alignment.center,
            gradient=ft.LinearGradient(begin=ft.alignment.top_left, end=ft.alignment.bottom_right,
                                       colors=[ft.Colors.INDIGO_900, ft.Colors.BLUE_500]),
            border_radius=ft.border_radius.only(bottom_left=40, bottom_right=40),
            content=ft.Column(
                [ft.Icon(ft.Icons.CHECKROOM, size=70, color=ft.Colors.WHITE),
                 ft.Text("Uniform Swap Finder", size=26, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                 ft.Text("Find the right size. Swap, don't buy.", size=13, color=ft.Colors.WHITE70)],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=6))

        fields = ([name, phone] if mode == "signup" else []) + [username, password]
        form = ft.Column(
            fields + [
                ft.ElevatedButton("Create account" if mode == "signup" else "Log in", on_click=submit,
                                  height=48, bgcolor=PRIMARY, color=ft.Colors.WHITE,
                                  style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12))),
                ft.TextButton("Already have an account? Log in" if mode == "signup"
                              else "New here? Create an account",
                              on_click=lambda e: show_auth("login" if mode == "signup" else "signup")),
                ft.Text("Demo login: ayesha / demo123", size=12, color=ft.Colors.GREY_600)
                if mode == "login" else ft.Container()],
            spacing=12, horizontal_alignment=ft.CrossAxisAlignment.CENTER)

        page.add(ft.Column([header, ft.Container(form, padding=24)], scroll=ft.ScrollMode.AUTO, expand=True))
        page.update()

    # ================= BROWSE =================
    def open_swap_dialog(item):
        mine = db.my_uniforms(state["user"]["id"], only_available=True)
        opts = [ft.dropdown.Option(key="0", text="I have nothing to offer")] + [
            ft.dropdown.Option(key=str(m["id"]), text=f"{m['item_type']} - {m['size']} ({m['school']})")
            for m in mine]
        offer = ft.Dropdown(label="Offer one of your items", options=opts, value="0")

        def send(e):
            offered = int(offer.value) if offer.value and offer.value != "0" else None
            ok, msg = db.create_swap(item["id"], state["user"]["id"], offered)
            page.close(dlg)
            toast(msg, ok)

        dlg = ft.AlertDialog(
            modal=True, title=ft.Text("Request swap"),
            content=ft.Column([ft.Text(f"{item['item_type']} - {item['size']} ({item['school']})"), offer],
                              tight=True, width=300),
            actions=[ft.TextButton("Cancel", on_click=lambda e: page.close(dlg)),
                     ft.ElevatedButton("Send request", on_click=send)])
        page.open(dlg)

    def uniform_card(item):
        mine = item["owner_id"] == state["user"]["id"]
        action = (pill("Your item", ft.Colors.GREY_200, ft.Colors.GREY_800) if mine else
                  ft.ElevatedButton("Request swap", icon=ft.Icons.SWAP_HORIZ,
                                    on_click=lambda e, it=item: open_swap_dialog(it)))
        return card(ft.Row([
            picture(item),
            ft.Column([
                ft.Text(f"{item['item_type']} - {item['size']}", size=16, weight=ft.FontWeight.BOLD),
                ft.Text(item["school"], size=12, color=ft.Colors.GREY_700),
                ft.Row([pill(item["condition"]), pill(item["gender"])], spacing=6, wrap=True),
                ft.Text(f"Owner: {item['owner_name']}", size=11, color=ft.Colors.GREY_600),
                action], spacing=3, expand=True)],
            vertical_alignment=ft.CrossAxisAlignment.START, spacing=12))

    def view_browse():
        results = ft.ListView(expand=True, spacing=10)
        search = ft.TextField(hint_text="Search school or item...", prefix_icon=ft.Icons.SEARCH,
                              border_radius=12, dense=True, value=state["q"], bgcolor=ft.Colors.WHITE)
        size_dd = ft.Dropdown(label="Size", options=options(SIZES, True), value=state["size"],
                              expand=True, dense=True, bgcolor=ft.Colors.WHITE)
        type_dd = ft.Dropdown(label="Item", options=options(ITEM_TYPES, True), value=state["type"],
                              expand=True, dense=True, bgcolor=ft.Colors.WHITE)

        def fill():
            rows = db.search_uniforms(state["q"], state["size"], state["type"])
            if rows:
                results.controls = [uniform_card(r) for r in rows]
            else:
                results.controls = [ft.Container(
                    padding=40, alignment=ft.alignment.center,
                    content=ft.Column([ft.Icon(ft.Icons.SEARCH_OFF, size=50, color=ft.Colors.GREY_500),
                                       ft.Text("No uniforms found", color=ft.Colors.GREY_600)],
                                      horizontal_alignment=ft.CrossAxisAlignment.CENTER))]

        def on_filter(e):
            state["q"], state["size"], state["type"] = search.value, size_dd.value, type_dd.value
            fill()
            page.update()

        search.on_change = on_filter
        size_dd.on_change = on_filter
        type_dd.on_change = on_filter
        fill()
        return ft.Column([search, ft.Row([size_dd, type_dd], spacing=8), results], expand=True, spacing=10)

    # ================= ADD UNIFORM =================
    def view_add():
        chosen = {"photo": None}
        school = ft.TextField(label="School name", prefix_icon=ft.Icons.SCHOOL, border_radius=12)
        item_type = ft.Dropdown(label="Item type", options=options(ITEM_TYPES), border_radius=12)
        size = ft.Dropdown(label="Size", options=options(SIZES), border_radius=12)
        condition = ft.Dropdown(label="Condition", options=options(CONDITIONS), border_radius=12)
        gender = ft.Dropdown(label="For", options=options(GENDERS), border_radius=12)
        preview = ft.Container(
            width=140, height=140, border_radius=16, bgcolor=ft.Colors.GREY_200,
            alignment=ft.alignment.center,
            content=ft.Icon(ft.Icons.ADD_A_PHOTO, size=44, color=ft.Colors.GREY_500))

        def on_pick(e: ft.FilePickerResultEvent):
            if not e.files:
                return
            f = e.files[0]
            if not f.path:
                return toast("Photo upload works in the desktop/mobile app.", False)
            ext = os.path.splitext(f.name)[1].lower() or ".jpg"
            new_name = uuid.uuid4().hex + ext
            shutil.copy(f.path, os.path.join(UPLOADS, new_name))
            chosen["photo"] = "uploads/" + new_name
            preview.content = ft.Image(src=chosen["photo"], width=140, height=140,
                                       fit=ft.ImageFit.COVER, border_radius=ft.border_radius.all(16))
            page.update()

        picker.on_result = on_pick

        def save(e):
            if not (school.value and school.value.strip() and item_type.value and size.value
                    and condition.value and gender.value):
                return toast("Please fill in every field.", False)
            db.add_uniform(state["user"]["id"], school.value.strip(), item_type.value, size.value,
                           condition.value, gender.value, chosen["photo"])
            toast("Uniform added!")
            go_to(2)

        return ft.ListView(spacing=12, expand=True, controls=[
            ft.Text("Add a uniform", size=22, weight=ft.FontWeight.BOLD),
            ft.Row([preview, ft.ElevatedButton(
                "Choose photo", icon=ft.Icons.PHOTO_LIBRARY,
                on_click=lambda e: picker.pick_files(file_type=ft.FilePickerFileType.IMAGE))],
                spacing=16, alignment=ft.MainAxisAlignment.START),
            school, item_type, size, condition, gender,
            ft.ElevatedButton("Save uniform", icon=ft.Icons.CHECK, on_click=save, height=48,
                              bgcolor=PRIMARY, color=ft.Colors.WHITE,
                              style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)))])

    # ================= MY ITEMS =================
    def view_mine():
        items = db.my_uniforms(state["user"]["id"])
        lst = ft.ListView(expand=True, spacing=10)

        def delete(item_id):
            db.delete_uniform(item_id)
            toast("Item deleted.")
            go_to(2)

        for it in items:
            lst.controls.append(card(ft.Row([
                picture(it, 80),
                ft.Column([
                    ft.Text(f"{it['item_type']} - {it['size']}", size=15, weight=ft.FontWeight.BOLD),
                    ft.Text(it["school"], size=12, color=ft.Colors.GREY_700),
                    pill(it["status"].capitalize(), STATUS_COLOR[it["status"]], ft.Colors.WHITE)],
                    spacing=3, expand=True),
                ft.IconButton(ft.Icons.DELETE_OUTLINE, icon_color=ft.Colors.RED_600,
                              tooltip="Delete", on_click=lambda e, i=it["id"]: delete(i))],
                vertical_alignment=ft.CrossAxisAlignment.CENTER, spacing=12)))
        if not items:
            lst.controls.append(ft.Container(
                padding=40, alignment=ft.alignment.center,
                content=ft.Text("You haven't added any uniforms yet.", color=ft.Colors.GREY_600)))
        return ft.Column([ft.Text("My uniforms", size=22, weight=ft.FontWeight.BOLD), lst],
                         expand=True, spacing=10)

    # ================= REQUESTS =================
    def request_card(r, incoming):
        offer_text = (f"Offers: {r['o_type']} - {r['o_size']} ({r['o_school']})"
                      if r["o_type"] else "Offers nothing in return")
        who = "From" if incoming else "Owner"
        lines = [
            ft.Row([ft.Text(f"{r['item_type']} - {r['size']}", size=15, weight=ft.FontWeight.BOLD, expand=True),
                    pill(r["status"].capitalize(), STATUS_COLOR[r["status"]], ft.Colors.WHITE)]),
            ft.Text(r["school"], size=12, color=ft.Colors.GREY_700),
            ft.Text(f"{who}: {r['other_name']}", size=12),
            ft.Text(offer_text, size=12, color=ft.Colors.GREY_700)]

        def act(fn, msg):
            fn(r["id"])
            toast(msg)
            go_to(3)

        if r["status"] == "accepted":
            lines.append(ft.Row([ft.Icon(ft.Icons.PHONE, size=16, color=ft.Colors.GREEN_700),
                                 ft.Text(f"Contact: {r['other_phone']}", color=ft.Colors.GREEN_800,
                                         weight=ft.FontWeight.W_600)]))
        if r["status"] == "pending":
            if incoming:
                lines.append(ft.Row([
                    ft.ElevatedButton("Accept", icon=ft.Icons.CHECK, bgcolor=ft.Colors.GREEN_600,
                                      color=ft.Colors.WHITE,
                                      on_click=lambda e: act(db.accept_swap, "Swap accepted!")),
                    ft.OutlinedButton("Decline", icon=ft.Icons.CLOSE,
                                      on_click=lambda e: act(db.decline_swap, "Request declined."))],
                    spacing=8))
            else:
                lines.append(ft.OutlinedButton("Cancel request", icon=ft.Icons.CANCEL,
                                               on_click=lambda e: act(db.cancel_swap, "Request cancelled.")))
        return card(ft.Column(lines, spacing=4))

    def view_requests():
        uid = state["user"]["id"]
        inc, out = db.incoming_requests(uid), db.outgoing_requests(uid)
        lst = ft.ListView(expand=True, spacing=10)
        lst.controls.append(ft.Text("Requests for my items", size=18, weight=ft.FontWeight.BOLD))
        lst.controls += [request_card(r, True) for r in inc] or [
            ft.Text("No requests yet.", color=ft.Colors.GREY_600)]
        lst.controls.append(ft.Text("Requests I sent", size=18, weight=ft.FontWeight.BOLD))
        lst.controls += [request_card(r, False) for r in out] or [
            ft.Text("You haven't sent any requests.", color=ft.Colors.GREY_600)]
        return lst

    # ================= MAIN APP SHELL =================
    def go_to(index):
        state["tab"] = index
        page.navigation_bar.selected_index = index
        render()

    def render():
        views = [view_browse, view_add, view_mine, view_requests]
        body.content = views[state["tab"]]()
        page.update()

    def logout(e):
        state["user"] = None
        state["tab"] = 0
        show_auth("login")

    def show_app():
        page.clean()
        page.appbar = ft.AppBar(
            title=ft.Text(f"Hi, {state['user']['name'].split()[0]}", weight=ft.FontWeight.BOLD),
            bgcolor=PRIMARY, color=ft.Colors.WHITE,
            actions=[ft.IconButton(ft.Icons.LOGOUT, icon_color=ft.Colors.WHITE,
                                   tooltip="Log out", on_click=logout)])
        page.navigation_bar = ft.NavigationBar(
            selected_index=0, on_change=lambda e: go_to(e.control.selected_index),
            destinations=[
                ft.NavigationBarDestination(icon=ft.Icons.SEARCH, label="Browse"),
                ft.NavigationBarDestination(icon=ft.Icons.ADD_CIRCLE_OUTLINE, label="Add"),
                ft.NavigationBarDestination(icon=ft.Icons.CHECKROOM, label="My items"),
                ft.NavigationBarDestination(icon=ft.Icons.SWAP_HORIZ, label="Requests")])
        page.add(body)
        state["tab"] = 0
        render()

    show_auth("login")


if __name__ == "__main__":
    db.init_db()
    ft.app(target=main, assets_dir=ASSETS)