import os 
import subprocess

schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Take the path to a file, and if the path exists and point to an executable .py python file, run it",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "file path to the python file",
                },
                "args": {
                    "type": "array",
                    "items": {
                        "type": "string",
                    },
                    "description": "optional list of arguments necessary for the execution of the python file",

                },
            },
            "required": ["file_path"],
        },
    },
}


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        if not valid_target_file :
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", target_file]
        if args:
            command.extend(args)
        completed_process = subprocess.run(command, timeout = 30, text = True, capture_output = True, cwd=working_dir_abs)
        output = []
        if completed_process.returncode != 0:
            output.append(f"Process exited with code {completed_process.returncode}")
        if not completed_process.stderr and not completed_process.stdout:
            output.append("No output produced")
        else :
            if completed_process.stdout:
                output.append(f"STDOUT: {completed_process.stdout}")
            if completed_process.stderr:   
                output.append(f"STDERR: {completed_process.stderr}")
        output_string = "\n".join(output)
        return output_string

        



    except Exception as e:
        return f"Error: executing Python file: {e}"