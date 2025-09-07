from bytevault import ByteVault

vault = ByteVault()

if not vault.load_metadata():
    vault.create_vault()
else:
    print("既存のByteVaultを読み込みました ")

def create():
    vault.write_file("example.txt", "Test!")
    vault.write_file("japanese.txt", "テストです")

def file_view():
    print(vault.read_file("example.txt"))
    print(vault.read_file("japanese.txt"))

def read():
    print(vault.list_files())

def file_del():
    vault.delete_file("example.txt")
    print(vault.list_files())
    vault.delete_file("japanese.txt")
    print(vault.list_files())
file_del() 