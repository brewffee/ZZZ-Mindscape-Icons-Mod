import os.path

import config

VALID_TYPES = { "tab", "select", "round", "portrait" }
DEFAULT_SETTINGS = { "offset": [0, 0], "scale": 0.7, "rotation": 0 }
EXTRA_KEYS = ("extra", "inherit", "copy")

# todo: trying to figure out if the default settings is okay
#   if an agent for some godforsaken reason is perfectly fine at
#   default settings (looking at you aria), their config would just
#   look like this
#   "select": {  },
#   thats weird as fuck looking. i dont like that.
#   ommission is also genuinely just not an option since ommission
#   means the resource doesnt exist for that skin. whatever
#   maybe i can just "default": true.
#   it's four twenty in the am and i'm overthinking

# --------------------------------------------------------------

def pre_check():
    if not bool(config.MOD_NAME):
        print("No mod name provided! Falling back to a default value...")
        config.MOD_NAME = "MyMod"

    if not bool(config.MOD_VERSION):
        print("No mod version provided! Falling back to a default value...")
        config.MOD_VERSION = "1.0.0"

    if not config.FILTER_EXCLUDE and not config.AGENTS:
        print(
            "`FILTER_EXCLUDE` is false, but no agents were specified! If you "
            "mean to process all agents, set `FILTER_EXCLUDE` to `True` in "
            "`config.py`! If not, make sure you have specified the agents you "
            "want to include in the `AGENTS` list!"
        )
        print("Nothing left to do, aborting...")
        exit(1)

    if not os.path.isfile(config.DATA_FILE):
        print(
            f"The data file `{config.DATA_FILE}` does not exist! Make sure the"
            "path provided to `DATA_FILE` in `config.py` is correct!"
        )
        print("Cannot resolve error automatically, aborting...")
        exit(1)

    if not config.SOURCE_DIR and not config.INI_ONLY:
        print(
            "No source directories specified! Please supply at least one "
            "directory to the `SOURCE_DIRS` list in `config.py`!"
        )
        print("Nothing left to do, aborting...")
        exit(1)

    if not config.VARIANTS:
        print(
            "No variants to generate! Ensure there is at least one variant"
            "inside of `SORUCE_DIR`, and that it is added to the `VARIANTS` "
            "list in `config.py`!"
        )
        print("Nothing left to do, aborting...")
        exit(1)

    if len(config.VARIANTS) != len(set(config.VARIANTS)):
        print(
            "Duplicate variant names found in config! Please fix the "
            "`VARIANTS` list in `config.py` before continuing!"
        )
        print("Cannot resolve error automatically, aborting...")
        exit(1)


    if not config.EXPORT_DIR:
        print(
            "No export directory specified! Please provide a valid export "
            "directory in `config.py`!"
        )
        print("Nothing left to do, aborting...")
        exit(1)
    else:
        # test access to dir
        try:
            test_path = os.path.join(config.EXPORT_DIR, "test.txt")
            with open(test_path, "w", encoding="utf-8") as f:
                f.write("Looking good!")
            os.remove(test_path)
        except Exception as e:
            print(
                f"Encountered an error while testing the export directory: {e}"
            )
            print("Cannot resolve error automatically, aborting...")
            exit(1)

    if not config.RESOURCE_TYPES:
        print(
            "No resource types specified! This may be due to an error in the " 
            "config. Please check that `RESOURCE_TYPES` in `config.py` has "
            "at least one value specified, or that the name is typed correctly."
            f"Accepted resource types are:  {', '.join(VALID_TYPES)}."
        )
        print("Nothing left to do, aborting...")
        exit(1)

    invalid_types = set(config.RESOURCE_TYPES) - VALID_TYPES
    if invalid_types:
        print(
            f"Unknown resource types: {', '.join(sorted(invalid_types))}! "
            "Please check that `RESOURCE_TYPES` in `config.py` has "
            "at least one value specified, or that the name is typed"
            " correctly. "
            f"\nAccepted resource types are: {', '.join(VALID_TYPES)}."
        )
        print("Cannot resolve error automatically, aborting...")
        exit(1)
