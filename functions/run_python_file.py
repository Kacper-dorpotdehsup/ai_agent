import os
import subprocess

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
