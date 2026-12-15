# Refactoring code

### Workspace scope
/src
Main running file: /src/app.py

### Targeting files and folders for suggested editing, do NOT edit other files outside this scope
/src/behaviors/behaviors.py

### Tasks (ignore done tasks)
1. Split the flashing taskbar notification functions into a separate class named TaskbarNotification, in a master class named WindowsNotification. Don't keep the functions in the TimerUpdateController class anymore.

### AI Agent can be allowed to do without asking
1. Compile files.

### Validation
1. Check compilation errors across /src.

### Notes (just personal notes, IGNORE this section)
Existing tasks:
1. Notification:
1a. Flashing taskbar icon, stop flashing.
2. Tree:
2a. Display
2b. Tree notifications
3. Syncing
4. Utils: assistant tags, tracking seconds, is_trackable_boost