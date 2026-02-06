from chimerax.core.commands import CmdDesc, OpenFileNameArg
from Qt.QtCore import Qt
from chimerax.core.commands import run

import os
import shutil

# CHANGE THESE STYLES IF NEEDED
TEMPLATE_STYLE = "col grey ; show surfaces,cartoons"
CANDIDATE_STYLE = "col #{0} red; show #{0} surfaces,cartoons ; transparency #{0} 50"


class Tinder:
	def __init__(self, session, folder):
		self.session = session

		run(session=self.session, text=f"close all", log=False) # clear all
		self.folder = os.path.abspath(folder)

		self.liked_dir = os.path.join(self.folder, "liked")
		self.trash_dir = os.path.join(self.folder, "trash")
		os.makedirs(self.liked_dir, exist_ok=True)
		os.makedirs(self.trash_dir, exist_ok=True)

		self.liked_count = 0
		self.trash_count = 0

		self.files = [
			os.path.join(self.folder, f)
			for f in sorted(os.listdir(self.folder))
			if f.endswith((".pdb", ".cif", ".mmcif"))
			and os.path.isfile(os.path.join(self.folder, f))
			and not f.startswith("template")
		]

		self.template = None
		for f in sorted(os.listdir(self.folder)):
			if f.startswith("template") and os.path.isfile(os.path.join(self.folder, f)):
				self.template = os.path.join(self.folder, f)
				break

		if not self.files:
			self.session.logger.info(f"No structure files found in {self.folder}, aborting")
			return

		self.candidate_model_id = 1
		if self.template is not None:
			self.candidate_model_id = 2
			run(session=self.session, text=f"open {self.template} logInfo false ; {TEMPLATE_STYLE}", log=False)
			session.logger.info(f"Template loaded: {os.path.basename(self.template)}")

		self.i = 0

		session.ui.register_for_keystrokes(self)
		session.logger.info(f"Tinder started for {len(self.files)} structures")
		session.logger.info('+ to 👍, - to 👎, Esc to abort') # couldn't use arrows as they are mapped for selection

		self._open_current()

	def _open_current(self):

		if self.i >= len(self.files):	
			run(session=self.session, text=f"close all", log=False)
			self.session.logger.info(f"Tinder finished with {self.liked_count} 👍 and {self.trash_count} 👎 structures")
			self.stop()
			return

		path = self.files[self.i]
		run(session=self.session, text=f"close #{self.candidate_model_id}", log=False)
		run(session=self.session, text=f"open {path} logInfo false ; {CANDIDATE_STYLE.format(self.candidate_model_id)}", log=False) 
		if self.template is not None:
			run(session=self.session, text=f"mm #2 to #1 logParameters false verbose false", log=False) # couldn't suppress all the log info, but it's a feature, not a bug :)
		self.session.logger.info(f"[{self.i+1}/{len(self.files)}] {os.path.basename(path)}")

	def _move_current(self, dest):
		path = self.files[self.i]
		target = os.path.join(dest, os.path.basename(path))
		shutil.move(path, target)
		self.i += 1
		self._open_current()

	def forwarded_keystroke(self, event):
		key = event.key()
		text = event.text()

		if key == Qt.Key_Escape:
			run(session=self.session, text=f"close all", log=False)
			self.session.logger.info("Tinder aborted ⛔")
			self.stop()
			return

		if text == "=" or text == "+":
			self.session.logger.info("👍")
			self.liked_count += 1
			self._move_current(self.liked_dir)
		elif text == "-":
			self.session.logger.info("👎")
			self.trash_count += 1
			self._move_current(self.trash_dir)

	def stop(self):
		self.session.ui.deregister_for_keystrokes(self)

def tinder(session, folder):
	Tinder(session, folder)

tinder_desc = CmdDesc(
	required=[("folder", OpenFileNameArg)]
)