import os

from google.genai import types # pyright: ignore[reportMissingImports]
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Overrides the specified files content with new content in the specified path, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path, relative to the working directory. Has to be provided.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The new content. Has to be provided.",
            ),
        },
    ),
)

def write_file(working_directory, file_path, content):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))
        if os.path.commonpath([abs_working_dir, target_file_path]) != abs_working_dir:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        file_path_for_directories_needed = os.path.abspath(os.path.join(target_file_path, ".."))
        if not os.path.exists(file_path_for_directories_needed):
            os.makedirs(file_path_for_directories_needed)
        
        with open(target_file_path, "w") as f:
            f.write(content)
        
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {e}"