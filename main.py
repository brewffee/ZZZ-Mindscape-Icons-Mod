import os
import pprint
import shutil

import ini
import masks
import agent_data
import config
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
agents_to_process = agent_data.collect()

# Generate mindscape textures
# textures.generate(agents_to_process, config.EXPORT_DIR)

#validate.post_check(agents_to_process)

# test
print(
    ini.create_header()
    + ini.create_constants(agents_to_process)
    + ini.create_override(agents_to_process)
    + ini.create_footer()
)

pprint.pp(agents_to_process)

# Generate INI file
#create_ini()

# Export to ZIP
#export()
