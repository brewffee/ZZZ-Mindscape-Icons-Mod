MOD_NAME: str = "Mindscape Icons"
MOD_VERSION: str = "3.4-dev"

# Mod author information to be printed in the INI file. I recommend updating
# this with your own contact and information if you're planning to share a
# modified copy with others. Can also be left blank if desired.
AUTHOR: str = "brewffee"
CONTACT: str = "@brewffee on Discord"
REPO_URL: str = "https://github.com/brewffee/ZZZ-Mindscape-Icons-Mod"

# A list of agent names to process or skip, will resolve to the agent objects
# provided in the agents.json file. Leave this value empty and FILTER_EXCLUDE
# set to True to process all agents.
AGENTS: list[str] = ["Aria"]

# If the filter should exclude (True) or only include (False) the agents
# specified in the AGENTS list
FILTER_EXCLUDE: bool = False

# todo write description
DATA_FILE: str = "agents.json"

# todo: i can do better
# Each variant uses a source directory named after the variant:
# SOURCE_DIR / variant / <Agent><Skin>.png
SOURCE_DIR: str = "sources_new"
VARIANTS: list[str] = ["M6", "M3"]
#todo: extra variants kind of work weird i prob want them to be this instead
#   SOURCE_DIR / agent / agentskin.png

EXPORT_DIR: str = "export"

# Should the export directory be cleaned before generation?
CLEAN_EXPORTS: bool = True

# todo:
#   I VERY MUCH NEED TO DO THIS RIGHT NOW
#   fall back to default variant if variant is missing?
VARIANT_FALLBACK: bool = True
#   .
#   fall back to default skin if skin is missing?
SKIN_FALLBACK: bool = True

# todo: not very important, will do last
#   Should the INI file be split into multiple files by icon type?
#   SPLIT_INI: bool = False

# If the generator should skip texture generation and only create the
# configuration file
INI_ONLY: bool = False

# A list of resource types to generate. Valid options can be "select", "tab",
# "round", or "portrait".
RESOURCE_TYPES: list[str] = ["select", "tab", "round"]

# The keybind used for switching between variants. If there are no additional
# variants, this field can also be left blank.
VARIANT_KEYBIND: str = "no_shift ctrl space"

# todo write description
EXTRA_VARIANT_KEYBIND: str = "ctrl shift space"

# todo: should probably make this optional
# The keybinds used for enabling/disabling each resource type. The order of
# the keybinds should match the order of the RESOURCE_TYPES list.
SKIN_KEYBINDS: list[str] = [
    "ctrl alt shift 1",         # enable/disable select icons
    "ctrl alt shift 2",         # enable/disable tab icons
    "ctrl alt shift 3",         # enable/disable round icons
    "ctrl alt shift 4",         # enable/disable portrait icons
]

#todo: not relevant to conf but ill put it here since i open this the most
#   some agents have zones where their icons will just get fucked and cropped out
#   once i look more into creating a potential gui for this, will need
#   figure out where EVERY agent's safe zones are (this is going to fucking suck)
#   i hate you hoyo

# todo: just remembered for portrait implementation i have to store
#   the dimensions for every agent's portrait. fuck.
#   oh and i have to store the safe zones for that too
#   for 800 different situations.
#   .
#   .
#   .
#   fuck
