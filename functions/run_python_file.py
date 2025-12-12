import os
import subprocess

from google.genai import types # pyright: ignore[reportMissingImports]
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Returns the stdout and stderr after running the file in the specified path, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path, relative to the working directory. Has to be provided.",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="A list of string arguments that will be used when running the file as console arguments. Optional (unless the run file reqires it).",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=[]):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))
        if os.path.commonpath([abs_working_dir, target_file_path]) != abs_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.exists(target_file_path):
            return f'Error: File "{file_path}" not found.'
        
        if file_path[-3: ] != ".py":
            return f'Error: "{file_path}" is not a Python file.'
        
        process_output = subprocess.run(["uv", "run", target_file_path, *args], timeout=30, capture_output=True)

        if not process_output.stdout and not process_output.stderr:
            return "No output produced"
        print()
        return (
            f"STDOUT:{process_output.stdout}\n" +
            f"STDERR:{process_output.stderr}\n" +
            ("Process exited with code X" if process_output.returncode != 0 else "")
        )

    except Exception as e:
        return f"Error: executing Python file: {e}"
