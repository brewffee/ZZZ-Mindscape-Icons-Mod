import os
import json
from copy import deepcopy

from config import FILTER_EXCLUDE, AGENTS, SOURCE_DIR, DATA_FILE, VARIANTS, \
    VARIANT_FALLBACK, SKIN_FALLBACK
from validate import VALID_TYPES, DEFAULT_SETTINGS

# --------------------------------------------------------------

def collect() -> tuple[list[dict], list]:
    print("Collecting agents...")

    with open(DATA_FILE, "rt", encoding="utf-8") as data_file:
        print(f"Using {DATA_FILE} as data source...")
        raw_data = json.load(data_file)

    # quick validation of agent names
    for agent in AGENTS:
        if agent not in raw_data:
            print(
                f"Requested agent '{agent}' could not be found! Make sure "
                "the name is spelled correctly, or add it to the data file."
            )


    # exclude/include filters
    if FILTER_EXCLUDE:
        raw_data = {k: data for k, data in raw_data.items() if k not in AGENTS}
    else:
        raw_data = {k: data for k, data in raw_data.items() if k in AGENTS}

    count = len(raw_data)
    print(f"Found {count} agent entr{'ies' if count != 1 else 'y'}!")
    # print([k for k in agent_data])
    print("")

    to_process = validate(raw_data)

    with_extras = list(dict.fromkeys(
        entry["agent"] for entry in to_process if entry["extra"]
    ))

    return (to_process, with_extras)


def validate(raw_data: dict) -> list[dict]:
    print("Validating agent entries...")

    entries = []
    invalid_entries = 0

    for [agent, agent_info] in raw_data.items():
        agent_entries, invalid = validate_agent(agent, agent_info)
        entries.extend(agent_entries)
        invalid_entries += invalid

    total = len(entries) + invalid_entries
    print(
        f"Found {len(entries)}/{total} valid agent skin entr"
        f"{"ies" if total != 1 else "y"}!"
    )
    print("")

    return entries


def validate_agent(agent: str, agent_info: dict) -> tuple[list[dict], int]:
    skin_data = agent_info.get("data")
    skin_config = agent_info.get("config")

    entries = []
    invalid_entries = 0

    # conf vs data match
    for skin in skin_config:
        if skin not in skin_data:
            print(
                f"[{agent}/{skin}] Found a skin configuration without any "
                f"associated data! Make sure '{skin}' exists under "
                f"'{agent}.data', or remove the configuration altogether."
            )
            invalid_entries += 1

    previous_skins = []

    for [i, (skin, resources)] in enumerate(skin_data.items()):
        skin_entries, invalid = validate_skin(
            agent, skin, i, resources, skin_config.get(skin), previous_skins
        )
        entries.extend(skin_entries)
        invalid_entries += invalid

        previous_skins.append((skin, i))

    return (entries, invalid_entries)


def validate_skin(agent: str, skin: str, index: int, resources: dict, skin_config: dict, previous_skins: list[tuple[str, int]]) -> tuple[list[dict], int]:
    if skin_config is None:
        print(
            f"[{agent}/{skin}] No configuration exists for this skin! Did you "
            f"forget to add an entry under '{agent}.config'?"
        )
        return [], 1

    skin_valid = True
    variant_names = list(skin_config)

    # hash type validation
    for [resource, _] in resources.items():
        if resource not in VALID_TYPES:
            print(
                f"[{agent}/{skin}] Unknown resource '{resource}'! Accepted "
                f"resource types are:  {', '.join(VALID_TYPES)}."
            )
            skin_valid = False

    entries = []
    invalid_entries = 0
    resolved_variants = []
    previous_config = None

    # inheritance
    for [variant, variant_config] in skin_config.items():
        resolved_config = resolve_variant_config(
            agent, skin, variant, variant_config, previous_config
        )

        if resolved_config is None:
            invalid_entries += 1
            previous_config = None
            continue

        resolved_variants.append((variant, resolved_config))
        previous_config = resolved_config

    extra_variants = []
    has_valid_base_variant = False

    # reg variants
    for [variant, variant_config] in resolved_variants:
        if variant_config.get("extra", False):
            extra_variants.append((variant, variant_config))
            continue

        entry = validate_variant(
            agent, skin, index, variant, variant_config,
            resources, skin_valid, variant_names, previous_skins
        )

        if entry is None:
            invalid_entries += 1
        else:
            entries.append(entry)
            has_valid_base_variant = True

    # before processing extras
    if not has_valid_base_variant:
        if extra_variants:
            print(
                f"[{agent}/{skin}] No valid base variants found! Cannot "
                "generate extra variants. Please fix any issues with base "
                "variants before adding an extra variant."
            )

        invalid_entries += len(extra_variants)
        return (entries, invalid_entries)

    # code duping but this is easier to do im(humble)o
    for [variant, variant_config] in extra_variants:
        entry = validate_variant(
            agent, skin, index, variant, variant_config,
            resources, skin_valid, variant_names, previous_skins
        )


        if entry is None: invalid_entries += 1
        else: entries.append(entry)

    return (entries, invalid_entries)


# todo: these are getting long as fuck, may introduce typed objects to handle common shit
def validate_variant(agent: str, skin: str, index: int, variant: str, variant_config: dict, resources: dict, skin_valid: bool, variant_names: list[str], previous_skins: list[tuple[str, int]]) -> dict | None:
    is_extra = variant_config.get("extra", False)

    #todo
    if not is_extra and variant not in VARIANTS:
        print(
            f"[{agent}/{skin}/{variant}] Unknown base variant. Ensure the "
            f"variant name is typed correctly, or mark it as extra if this is "
            f"a special resource. "
        )
        return None

    resource_config = {
        r: settings for r, settings in variant_config.items() if r not in ("extra", "inherit")
    }

    if not validate_resources(agent, skin, variant, resource_config, resources):
        return None

    if not skin_valid:
        return None

    source_path = resolve_source_path(
        agent, skin, index, variant, variant_names, previous_skins
    )

    if source_path is None:
        print(
            f"[{agent}/{skin}/{variant}] Couldn't find a source file for "
            f"skin '{skin}'! Make sure the file for this variant exists "
            f"inside '{SOURCE_DIR}/{variant}'. Skipping this entry..."
        )
        return None

    return {
        "agent": agent,
        "variant": variant,
        "skin": skin,
        "index": index,
        "extra": is_extra,
        "data": resources,
        "config": resource_config,
        "source": source_path,
    }


def validate_resources(agent: str, skin: str, variant: str, resource_config: dict, resources: dict) -> bool:
    valid = True

    for resource, settings in resource_config.items():
        if resource not in VALID_TYPES:
            print(
                f"[{agent}/{skin}] Unknown resource '{resource}'! Accepted "
                f"resource types are:  {', '.join(VALID_TYPES)}."
            )
            valid = False
        elif resource not in resources:
            print(
                f"[{agent}/{skin}/{variant}/{resource}] Configuration exists "
                f"for '{resource}', but its hash is missing. Make sure "
                f"'{resource}: '<hash>' exists inside '{agent}.data.{skin}'."
            )
            valid = False

    return valid


def resolve_variant_config(agent: str, skin: str, variant: str, variant_config: dict, previous_config: dict | None) -> dict | None:
    is_extra = variant_config.get("extra", False)
    inherit_variant = variant_config.get("inherit", False)

    # variant level
    if inherit_variant:
        if previous_config is None:
            print(
                f"[{agent}/{skin}/{variant}] Cannot inherit from the previous "
                "variant because no valid previous configuration exists!"
            )
            return None

        resolved_config = { r: deepcopy(config) for r, config in previous_config.items() if r != "extra" }
    else:
        resolved_config = {}

    for resource, settings in variant_config.items():
        if resource in ("extra", "inherit"):
            continue

        # resource level
        if settings.get("inherit", False):
            if previous_config is None or resource not in previous_config:
                print(
                    f"[{agent}/{skin}/{variant}/{resource}] Cannot inherit "
                    "this resource because it doesn't exist in the "
                    "previous variant!"
                )
                return None

            resolved_settings = deepcopy(previous_config[resource])
        elif inherit_variant and resource in resolved_config:
            resolved_settings = deepcopy(resolved_config[resource])
        else:
            resolved_settings = deepcopy(DEFAULT_SETTINGS)

        # prop level
        for setting, value in settings.items():
            if setting == "inherit":
                continue

            if value == "inherit":
                if (previous_config is None or resource not in previous_config or setting not in previous_config[resource]):
                    print(
                        f"[{agent}/{skin}/{variant}/{resource}/{setting}] "
                        "Cannot inherit this setting because it doesn't "
                        "exist in the previous variant!"
                    )
                    return None

                resolved_settings[setting] = deepcopy(previous_config[resource][setting])
            else:
                resolved_settings[setting] = value

        resolved_config[resource] = resolved_settings

    resolved_config["extra"] = is_extra

    return resolved_config


def get_source_path(agent: str, skin: str, variant: str, index: int) -> str:
    # default skin (0) doesn't use a skin name in the source file
    source_names = (
        [f"{agent}{skin}.png", f"{agent}.png"] if index == 0 else [f"{agent}{skin}.png"]
    )

    source_dir = os.path.join(SOURCE_DIR, variant)

    for source_name in source_names:
        source_path = os.path.join(source_dir, source_name)

        # verify a source file exists in <SRC>/<Agent>[Skin].png
        if os.path.isfile(source_path):
            return source_path

    return os.path.join(source_dir, source_names[0])

def resolve_source_path(agent: str, skin: str, index: int, variant: str, vairant_names: list[str], previous_skins: list[tuple[str, int]]) -> str | None:
    source_path = get_source_path(agent, skin, variant, index)

    if os.path.isfile(source_path):
        return source_path

    # variant fallback, uses first source
    if VARIANT_FALLBACK:
        for fallback in vairant_names:
            if fallback == variant: continue

            fallback_path = get_source_path(agent, skin, fallback, index)

            if os.path.isfile(fallback_path):
                print(
                    f"[{agent}/{skin}/{variant}] No source file for this "
                    f"variant! Falling back to '{fallback}' instead..."
                )
                return fallback_path

    # skin fallback, uses previous valid*** source
    if SKIN_FALLBACK:
        # when designing the system for this in notepad, i did not stop and think
        # that i should probably place the index first like a normal person
        # now i am in too deep and do not want to look back (5 minute fix). Enjoy
        # the reverse fori loop (it's better than my for for for if for loop (you could call it a "four" loop!!))
        for [fallback, i] in reversed(previous_skins):
            fallback_path = get_source_path(agent, fallback, variant, i)

            if os.path.isfile(fallback_path):
                print(
                    f"[{agent}/{skin}/{variant}] No source file for this "
                    f"skin! Falling back to '{fallback}' instead..."
                )
                return fallback_path

    return None


# todo: i kind of hate reading logs lets just summary error at the end
#   collect error msgs will also need custom logger util fuuuck
