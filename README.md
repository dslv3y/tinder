# Installation
Download the `tinder` folder and install it using `devel install ~/Downloads/tinder` in ChimeraX command line.

! There are default hardcoded styles for the template and candidate structures. You can modify them in the `src/cmd.py` script if needed. If already installed, you can clean the source fold with `devel clean ~/Downloads/tinder` and the reinstall with the new styles.

# Usage
! The script will close all models in the session when initialized as it heavily relies on the hardcoded IDs of models :)

- Use the command `tinder <path_to_folder_with_structures>` in ChimeraX command line.* The script will generate `liked` and `trash` folders in the input directory and *move* the structures to these folders based the input selection
- (optional) Use a template/target structure to align every candidate. Provide a template structure named `template.[pdb|cif|mmcif]` in the input directory. Every candidate structure will be aligned to this template when opened

# Example
```
tinder ~/Downloads/test_tinder
```
