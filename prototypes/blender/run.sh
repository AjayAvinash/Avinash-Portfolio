# usage: run.sh script.py key=val ...   prints only results and errors
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P "$1" -- "${@:2}" 2>&1 | grep -E "DONE|Error|line [0-9]|instances"
