import os
from config import MAX_CHARS_READ_PER_FILE

from google.genai import types # pyright: ignore[reportMissingImports]
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Returns content of a file in the specified path, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path, relative to the working directory. Has to be provided.",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))
        if os.path.commonpath([abs_working_dir, target_file_path]) != abs_working_dir:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        with open(target_file_path, "r") as f:
            file_content_string = f.read(MAX_CHARS_READ_PER_FILE + 1)
            if len(file_content_string) > MAX_CHARS_READ_PER_FILE:
                file_content_string =  ( 
                    file_content_string[ :-1] +
                    f"[...File \"{file_path}\" truncated at {MAX_CHARS_READ_PER_FILE} characters]"
                )
        return file_content_string

    except Exception as e:
        return f"Error: {e}"