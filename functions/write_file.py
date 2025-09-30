import os
from google.genai import types

def write_file(working_directory, file_path, content):
    abs_working_directory = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

    if not abs_file_path.startswith(abs_working_directory):
        return f'Error: Cannot write "{file_path}" as it is outside the permitted working directory'
    
    try:
        if not os.path.exists(os.path.dirname(abs_file_path)):
            os.makedirs(os.path.dirname(abs_file_path))
        
        with open(abs_file_path, "w") as f:
            f.write(content)
        
        return f'Successfully wrote to "{file_path} ({len(content)} characters written)'
    except Exception as e:
        return f'Error writing file content of "{file_path}"'
    
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description=f"Writes content to the file or creates it if it doesn't exist in the specified directory, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The name of the file to write the content to, relative to the working directory. If not provided, don't write to any files.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write to the file.",
            ),
        },
    ),
)