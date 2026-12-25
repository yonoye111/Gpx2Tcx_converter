from lxml import etree
import tkinter as tk
from tkinter import filedialog
import os
import sys
import glob
#from PyQt5.QtWidgets import QApplication, QFileDialog

def is_colab():
  return (
      'COLAB_RELEASE_TAG' in os.environ
      or 'COLAB_BACKEND_VERSION' in os.environ
      or 'google.colab' in sys.modules
  )

def _select_files_colab() -> tuple[str, ...]:
  candidates = sorted(
      set(glob.glob('*.tcx') + glob.glob('/content/**/*.tcx', recursive=True))
  )
  if not candidates:
    print('.tcx ファイルが見つかりません。左のファイルパネルから /content に')
    print('アップロードしてから再実行してください。')
    return ()

  print(
      'TCXファイルを番号で選んでください（複数可: 例 1,2-4,7 / すべて:'
      ' all）:'
  )
  for i, c in enumerate(candidates, 1):
    print(f'  {i}: {c}')
  try:
    raw = input('番号 (Enterで1): ').strip() or '1'
    if raw.lower() == 'all':
      return tuple(os.path.abspath(c) for c in candidates)

    indices = []
    for part in raw.split(','):
      token = part.strip()
      if not token:
        continue
      if '-' in token:
        bounds = token.split('-')
        if len(bounds) != 2:
          raise ValueError
        start_num = int(bounds[0].strip())
        end_num = int(bounds[1].strip())
        if start_num > end_num:
          raise ValueError
        indices.extend(range(start_num - 1, end_num))
      else:
        indices.append(int(token) - 1)

    if not indices or any(idx < 0 or idx >= len(candidates) for idx in indices):
      raise IndexError

    unique_indices = list(dict.fromkeys(indices))
    return tuple(os.path.abspath(candidates[idx]) for idx in unique_indices)
  except (ValueError, IndexError, EOFError):
    print('選択が無効です。')
    return ()

def open_file_dialog():
    root = tk.Tk()
    root.withdraw()  # 余計な小窓を隠す
    selected_files = filedialog.askopenfilenames(
        title="TCXファイルを選択",
        filetypes=[("TCX Files", "*.tcx")]
    )
    root.destroy()
    return list(selected_files)

def main():
    # Load the schema and the XML file
    schema_path = "TrainingCenterDatabasev2.xsd"  # Replace with the path to the Garmin TCX schema
    if len(sys.argv) < 2:
        print("usage: python Code_for_Validation5.py <TCXファイル名>")
        # Open file dialog to select multiple files
        if is_colab():
            file_paths = _select_files_colab()
        else:
            file_paths = open_file_dialog()
        if not file_paths:
            print('ファイルが選択されませんでした。')
            sys.exit(1)
    else:
      file_paths = tuple(
        p.strip() for arg in sys.argv[1:] for p in arg.split(",") if p.strip()
      )
    # Process each file
    for file_path in file_paths:
        print(f"Processing: {file_path}")
    #    with open(file_path, 'r', encoding='utf-8') as file:
    #        content = file.read()
    #        print(content[:100])  # Print the first 100 characters as an example


    #input_file = tkinter.filedialog.askopenfilename(filetypes=[("tcxfile", "*.tcx")])
        basename_without_ext = os.path.splitext(os.path.basename(file_path))[0]
        output_file2 = basename_without_ext+".tcx"
        xml_path = output_file2

        try:
            # Parse the schema
            with open(schema_path, 'rb') as schema_file:
                schema_root = etree.XML(schema_file.read())
                schema = etree.XMLSchema(schema_root)

            # Parse and validate the XML file
            with open(xml_path, 'rb') as xml_file:
                xml_doc = etree.parse(xml_file)

            # Validate and capture errors
            is_valid = schema.validate(xml_doc)
            if is_valid:
                print("The TCX file is valid!")
            else:
                # Retrieve detailed error log
                for error in schema.error_log:
                    print(f"Line {error.line}, Column {error.column}: {error.message}")

        except etree.XMLSchemaParseError as e:
            print(f"Schema parsing error: {e}")
        except etree.XMLSyntaxError as e:
            print(f"XML syntax error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")


if __name__ == '__main__':
    main()
