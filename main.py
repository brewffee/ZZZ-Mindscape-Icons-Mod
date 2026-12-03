import os
import pprint
import shutil

import ini
import masks
import agent_data
import config
import textures
import validate

# --------------------------------------------------------------

validate.pre_check()

# Clean export dir
if config.CLEAN_EXPORTS:
    print("Force clean requested! Recreating export directory...")
    shutil.rmtree(config.EXPORT_DIR, ignore_errors=True)

os.makedirs(config.EXPORT_DIR, exist_ok=True)

# Generate texture masks
masks.generate()

# collect required agents
(agents_to_process, agents_with_extras) = agent_data.collect()

print("agents with extras ")
pprint.pp(agents_with_extras)

#
#pprint.pp(agents_to_process)

# Generate mindscape textures
if not config.INI_ONLY:
    textures.generate(agents_to_process, config.EXPORT_DIR)

# todo: in all honesty i completely forgot wtf i wanted to do with that
#validate.post_check(agents_to_process)

# Generate INI file
ini.write_config(agents_to_process)

# Export to ZIP
#export()
