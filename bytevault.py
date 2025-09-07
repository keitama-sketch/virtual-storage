import pickle
from datetime import datetime

# ByteVault - 仮想ストレージシステム
STORAGE = 1024 * 1024  # 1MB
BLOCK_SIZE = 512     # ブロックサイズ
TOTAL_BLOCKS = STORAGE // BLOCK_SIZE
METADATA_OFFSET = 0  # メタデータ保存位置
DATA_START_OFFSET = 4096  # データ開始位置（4KB後）

class VirtualFile:
    """仮想ファイルクラス"""
    def __init__(self, name, size, offset, created_time=None):
        self.name = name
        self.size = size
        self.offset = offset
        self.created_time = created_time or datetime.now()
        self.modified_time = self.created_time
        self.is_deleted = False

class ByteVault:
    """ByteVault - 仮想ストレージシステム"""
    def __init__(self, vault_name="bytevault.img"):
        self.vault_name = vault_name
        self.files = {}
        self.next_offset = DATA_START_OFFSET
        
    def create_vault(self):
        """ByteVaultを作成"""
        print(f"ByteVault作成中...")
        print(f"サイズ: {STORAGE:,} bytes ({STORAGE/(1024*1024):.1f} MB)")
        print(f"ブロックサイズ: {BLOCK_SIZE} bytes")
        print(f"総ブロック数: {TOTAL_BLOCKS}")
        
        with open(self.vault_name, "wb") as f:
            f.write(b'\x00' * STORAGE)
        
        self.save_metadata()
        print(f"ByteVault '{self.vault_name}' が作成されました")
        
    def save_metadata(self):
        """メタデータをpickleで保存"""
        metadata = {
            'files': self.files,
            'next_offset': self.next_offset,
            'created_time': datetime.now()
        }
        
        pickled_data = pickle.dumps(metadata)
        
        with open(self.vault_name, "r+b") as f:
            f.seek(METADATA_OFFSET)
            f.write(len(pickled_data).to_bytes(4, 'little'))  # データサイズを保存
            f.write(pickled_data)
            
    def load_metadata(self):
        """メタデータをpickleから読み込み"""
        try:
            with open(self.vault_name, "rb") as f:
                f.seek(METADATA_OFFSET)
                size_bytes = f.read(4)
                if len(size_bytes) < 4:
                    return False
                    
                data_size = int.from_bytes(size_bytes, 'little')
                if data_size == 0:
                    return False
                    
                pickled_data = f.read(data_size)
                metadata = pickle.loads(pickled_data)
                
                self.files = metadata.get('files', {})
                self.next_offset = metadata.get('next_offset', DATA_START_OFFSET)
                return True
                
        except (FileNotFoundError, pickle.UnpicklingError):
            return False
            
    def write_file(self, filename, content):
        """ファイルを書き込み"""
        content_bytes = content.encode('utf-8') if isinstance(content, str) else content
        
        if self.next_offset + len(content_bytes) > STORAGE:
            print(f"エラー: ファイルサイズが仮想ストレージの容量を超えています")
            return False
        
        # 既存ファイルがあれば削除
        if filename in self.files:
            self.delete_file(filename)
            
        virtual_file = VirtualFile(filename, len(content_bytes), self.next_offset)
        
        with open(self.vault_name, "r+b") as f:
            f.seek(self.next_offset)
            f.write(content_bytes)
        
        self.files[filename] = virtual_file
        self.next_offset += len(content_bytes)
        self.save_metadata()
        
        print(f"ファイル '{filename}' を保存しました")
        print(f"サイズ: {len(content_bytes)} bytes, オフセット: {virtual_file.offset}")
        return True
        
    def read_file(self, filename, as_text=True):
        """ファイルを読み取り"""
        if filename not in self.files or self.files[filename].is_deleted:
            print(f"エラー: ファイル '{filename}' が見つかりません")
            return None
            
        virtual_file = self.files[filename]
        
        try:
            with open(self.vault_name, "rb") as f:
                f.seek(virtual_file.offset)
                data = f.read(virtual_file.size)
            
            # テキストとして読み取る場合はデコード
            if as_text:
                try:
                    return data.decode('utf-8')
                except UnicodeDecodeError:
                    print(f"警告: '{filename}' はバイナリファイルのようです。バイト形式で返します。")
                    return data
            else:
                return data
                
        except FileNotFoundError:
            print(f"エラー: {self.vault_name} が見つかりません")
            return None
            
    def delete_file(self, filename):
        """ファイルを削除"""
        if filename not in self.files or self.files[filename].is_deleted:
            print(f"エラー: ファイル '{filename}' が見つかりません")
            return False
            
        virtual_file = self.files[filename]
        
        self._normal_delete(virtual_file)
        virtual_file.is_deleted = True
        print(f"ファイル '{virtual_file.name}' を削除しました")
            
        self.save_metadata()
        return True
        
    def _normal_delete(self, virtual_file):
        with open(self.vault_name, "r+b") as f:
            f.seek(virtual_file.offset)
            f.write(b'\x00' * virtual_file.size)
        print(f"削除: '{virtual_file.name}'")
        
        
    def list_files(self):
        """ファイル一覧表示"""
        print("\n=== ByteVault ファイル一覧 ===")
        if not self.files:
            print("ファイルがありません")
            return
            
        active_files = {name: file for name, file in self.files.items() if not file.is_deleted}
        deleted_files = {name: file for name, file in self.files.items() if file.is_deleted}
        
        if active_files:
            print("アクティブなファイル:")
            for name, file in active_files.items():
                print(f"{name} - {file.size} bytes - 作成: {file.created_time.strftime('%Y-%m-%d %H:%M:%S')}")
                
        if deleted_files:
            print("削除済みファイル:")

            """完全削除の実装が間に合いませんでした"""
            # for name, file in deleted_files.items():
            #     print("完全消去するには vault.purge_deleted_files() を実行")
    # def purge_deleted_files(self):
    #     """削除済みファイルを完全消去"""
    #     deleted_files = [name for name, file in self.files.items() if file.is_deleted]
        
    #     if not deleted_files:
    #         print("削除済みファイルはありません")
    #         return
            
    #     print(f"\n{len(deleted_files)}個の削除済みファイルを完全消去します...")
        
    #     for filename in deleted_files:
    #         virtual_file = self.files[filename]
    #         self._complete_wipe(virtual_file)
    #         del self.files[filename]
        
    #     self.save_metadata()
    #     print("全ての削除済みファイルが完全消去されました")

