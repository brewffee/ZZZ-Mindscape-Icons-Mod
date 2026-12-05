import os
from textwrap import dedent, wrap

from config import (
    AUTHOR, CONTACT, MOD_NAME, MOD_VERSION, REPO_URL,
    RESOURCE_TYPES, SKIN_KEYBINDS, VARIANT_KEYBIND, VARIANTS,
    EXTRA_VARIANT_KEYBIND, EXPORT_DIR
)

def create_header():
    text = f"{MOD_NAME} v{MOD_VERSION}"
    return f"; {text} {'-' * (56 - len(text))}\n\n"


def create_toggle(resource_type: str, keybind: str) -> tuple[str, str]:
    return (
        f"global persist $use{resource_type} = 1\n",
        dedent(f"""\

            [KeyToggle{resource_type}]
            key = {keybind}
            type = cycle
            $use{resource_type} = 0,1
        """)
    )


def create_constants(entries: list[dict]) -> str:
    has_variants = len(VARIANTS) > 1
    has_resource_toggles = len(RESOURCE_TYPES) > 1

    # calc max possible extra variants
    extra_variant_pairs = {}

    for entry in entries:
        if entry["extra"]:
            agent_skin = (entry["agent"], entry["skin"])
            extra_variant_pairs[agent_skin] = (
                extra_variant_pairs.get(agent_skin, 0) + 1
            )

    max_extras = max(extra_variant_pairs.values(), default=0)
    has_extra_variants = max_extras > 0

    if not has_variants and not has_extra_variants and not has_resource_toggles:
        return ""

    constants_section = dedent(f"""\
        ; Constants {'-' * (56 - 9)}

        [Constants]
    """)

    # var creation for variants
    if has_variants:
        constants_section += "global persist $variant = 0\n"

    if has_extra_variants:
        constants_section += "global persist $extraVariant = 0\n"

    # var creation of toggles
    select_toggle, tab_toggle, round_toggle, portrait_toggle = (("", ""),) * 4

    if has_resource_toggles:
        if len(SKIN_KEYBINDS) < len(RESOURCE_TYPES):
            print(
                "Not enough keybinds in config! Make sure the SKIN_KEYBINDS "
                "list has enough entries to match the types listed in "
                "RESOURCE_TYPES!"
            )
            print("Cannot resolve error automatically, aborting...")
            exit(1)

        indexes = { type: i for (i, type) in enumerate(RESOURCE_TYPES) }

        if "select" in RESOURCE_TYPES:
            select_toggle = create_toggle("Select", SKIN_KEYBINDS[indexes["select"]])
            constants_section += select_toggle[0]

        if "tab" in RESOURCE_TYPES:
            tab_toggle = create_toggle("Tab", SKIN_KEYBINDS[indexes["tab"]])
            constants_section += tab_toggle[0]

        if "round" in RESOURCE_TYPES:
            round_toggle = create_toggle("Round", SKIN_KEYBINDS[indexes["round"]])
            constants_section += round_toggle[0]

        if "portrait" in RESOURCE_TYPES:
            portrait_toggle = create_toggle("Portrait", SKIN_KEYBINDS[indexes["portrait"]])
            constants_section += portrait_toggle[0]

    # keybind section for variants
    if has_variants:
        if not VARIANT_KEYBIND:
            print(
                "VARIANT_KEYBIND is empty, but multiple variants are present! "
                "Please specify a variant keybind in `config.py`!"
            )
            print("Cannot resolve error automatically, aborting...")
            exit(1)

        constants_section += dedent(f"""\

            [KeySwapVariant]
            key = {VARIANT_KEYBIND}
            type = cycle
            $variant = {','.join(str(i) for i in range(len(VARIANTS)))}
        """)

    # keybind section for extra variants
    if has_extra_variants:
        if not EXTRA_VARIANT_KEYBIND:
            print(
                "EXTRA_VARIANT_KEYBIND is empty, but extra variants are present! "
                "Please specify an extra variant keybind in `config.py`!"
            )
            print("Cannot resolve error automatically, aborting...")
            exit(1)

        constants_section += dedent(f"""\

            [KeySwapExtraVariant]
            key = {EXTRA_VARIANT_KEYBIND}
            type = cycle
            $extraVariant = {','.join(str(i) for i in range(max_extras + 1))}
        """)

    # keybind sections for types
    constants_section += select_toggle[1]
    constants_section += tab_toggle[1]
    constants_section += round_toggle[1]
    constants_section += portrait_toggle[1]

    return constants_section


def get_resource_entry(entry: dict) -> dict:
    while entry.get("copy", False):
        entry = entry["copy_target"]

    return entry

def create_override(entries: list[dict]) -> str:
    agent_skins = {}

    for entry in entries:
        key = (entry["agent"], entry["skin"])

        if key not in agent_skins:
            agent_skins[key] = {
                "index": entry["index"],
                "entries": [],
            }

        agent_skins[key]["entries"].append(entry)

    overrides = dedent(f"""\
    
        ; Overrides {'-' * (56 - 9)}
    """)

    for [(agent, skin), skin_data] in agent_skins.items():
        skin_index = skin_data["index"]
        skin_entries = skin_data["entries"]

        skin_suffix = "" if skin_index == 0 else skin

        header = agent if skin_index == 0 else f"{agent} ({skin})"
        overrides += f"\n; {header} " + "-" * (56 - len(header)) + "\n"

        for resource_type in RESOURCE_TYPES:
            resource = resource_type.lower()

            resource_entries = [
                e for e in skin_entries
                if resource in e["data"] and resource in get_resource_entry(e)["config"]
            ]

            if not resource_entries:
                continue

            texture_hash = resource_entries[0]["data"][resource]
            override_name = f"{agent}{skin_suffix}{resource_type.title()}"

            overrides += dedent(f"""\

                [TextureOverride{override_name}]
                hash = {texture_hash}
                if $use{resource_type.title()} == 1
                """)

            normal_entries = [e for e in resource_entries if not e["extra"]]
            extra_entries = [e for e in resource_entries if e["extra"]]

            if not extra_entries:
                for [i, entry] in enumerate(normal_entries):
                    variant_index = VARIANTS.index(entry["variant"])

                    resource_entry = get_resource_entry(entry)
                    resource_skin_suffix = "" if resource_entry["index"] == 0 else resource_entry["skin"]

                    resource_name = (
                        f"Resource{resource_entry['agent']}{resource_skin_suffix}"
                        f"{resource_entry['variant']}{resource_type.title()}"
                    )

                    condition = "if" if i == 0 else "else if"
                    overrides += (
                        f"\t{condition} $variant == {variant_index}\n"
                        f"\t\tthis = {resource_name}\n"
                    )

                overrides += "\tendif\n"
            else:
                overrides += "\tif $extraVariant == 0\n"

                for [i, entry] in enumerate(normal_entries):
                    variant_index = VARIANTS.index(entry["variant"])

                    resource_entry = get_resource_entry(entry)
                    resource_skin_suffix = "" if resource_entry["index"] == 0 else resource_entry["skin"]

                    resource_name = (
                        f"Resource{resource_entry['agent']}{resource_skin_suffix}"
                        f"{resource_entry['variant']}{resource_type.title()}"
                    )

                    condition = "if" if i == 0 else "else if"
                    overrides += (
                        f"\t\t{condition} $variant == {variant_index}\n"
                        f"\t\t\tthis = {resource_name}\n"
                    )

                overrides += "\t\tendif\n"

                for [i, entry] in enumerate(extra_entries, start=1):
                    resource_name = (
                        f"Resource{agent}{skin_suffix}"
                        f"{entry['variant']}{resource_type.title()}"
                    )

                    condition = "if" if i == 0 else "else if"
                    overrides += (
                        f"\t{condition} $extraVariant == {i}\n"
                        f"\t\tthis = {resource_name}\n"
                    )

                overrides += "\tendif\n"

            overrides += "endif\n\n"

            # resource sections
            for entry in resource_entries:
                if entry["copy"]: continue

                resource_name = (
                    f"Resource{agent}{skin_suffix}"
                    f"{entry['variant']}{resource_type.title()}"
                )

                filename = (
                    f"{resource}/"
                    f"{agent}{skin_suffix}{entry['variant']}.png"
                )

                overrides += dedent(f"""\
                    [{resource_name}]
                    filename = {filename}
                """)

    return overrides


def create_footer() -> str:
    author_line = (
        f"; Generated by {AUTHOR}'s {MOD_NAME} generator :3c"
    ) if AUTHOR else ""

    contact_line = (
        f"; If you have any issues with this mod, please contact me at "
        f"{CONTACT}!"
    ) if CONTACT else ""

    repo_line = (
        f"; The source code for this mod generator can be found at: "
        f"{REPO_URL}"
    ) if REPO_URL else ""

    footer_content = []

    for line in (author_line, contact_line, "; ", repo_line):
        if line:
            footer_content.extend(
                wrap(line, width=60, subsequent_indent="; ")
            )

    return "\n" + "\n".join(footer_content) + "\n"


def write_config(entries: list[dict]) -> None:
    print("Creating INI configuration file...")
    mod_folder = os.path.join(EXPORT_DIR, MOD_NAME)

    if not os.path.exists(mod_folder):
        os.makedirs(mod_folder)

    ini_path = os.path.join(mod_folder, f"{MOD_NAME.replace(" ", "")}.ini")

    try:
        with open(ini_path, 'w', encoding='utf-8') as output:
            output.write(
                create_header() +
                create_constants(entries) +
                create_override(entries) +
                create_footer()
            )

            print(f"Configuration file wrote to {ini_path}!")
    except Exception as e:
        print(f"Encountered an error while writing the mod INI: {e}")
        print("Cannot resolve error automatically, aborting...")
        exit(1)
