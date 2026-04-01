"""
models.py
Chứa các định nghĩa về đối tượng Sinh viên và cấu trúc dữ liệu B-Tree (Cây 2-3).
"""
class Student:
    """Đại diện cho một thực thể Sinh viên trong hệ thống."""
    
    def __init__(self, student_id: str, name: str, gender: str):
        self.student_id = student_id
        self.name = name
        self.gender = gender

    def __str__(self):
        return f"{self.student_id} - {self.name}"


class BTreeNode:
    """Cấu trúc một Node trong B-Tree."""
    
    def __init__(self, leaf=False):
        self.leaf = leaf
        self.keys = []      
        self.values = []    # Mảng 2 chiều: Mỗi phần tử là một list chứa các object Student (hỗ trợ trùng lặp key)
        self.children = []  


class BTree:
    """
    Cấu trúc B-Tree bậc 3 (Cây 2-3).
    Sử dụng thuật toán Bottom-Up Split để xử lý tràn Node.
    """
    
    def __init__(self, order=3):
        self.root = BTreeNode(leaf=True)
        self.order = order

    def _find_and_append(self, node: BTreeNode, key: str, value: Student) -> bool:
        """Kiểm tra và thêm sinh viên vào danh sách nếu key đã tồn tại trong cây."""
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        
        if i < len(node.keys) and key == node.keys[i]:
            node.values[i].append(value)
            return True
            
        if node.leaf:
            return False
            
        return self._find_and_append(node.children[i], key, value)

    def insert(self, key: str, value: Student):
        """Chèn một bản ghi mới vào B-Tree."""
        if self._find_and_append(self.root, key, value):
            return

        _, split_key, split_val, split_right = self._insert_bottom_up(self.root, key, value)
        
        # Tạo Root mới nếu Root cũ bị phân tách
        if split_key is not None:
            new_root = BTreeNode(leaf=False)
            new_root.keys = [split_key]
            new_root.values = [split_val]
            new_root.children = [self.root, split_right]
            self.root = new_root

    def _insert_bottom_up(self, node: BTreeNode, key: str, value: Student):
        """Hàm đệ quy xử lý chèn phần tử và phân tách node từ dưới lên."""
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        
        if node.leaf:
            node.keys.insert(i, key)
            node.values.insert(i, [value])
        else:
            _, split_key, split_val, split_right = self._insert_bottom_up(node.children[i], key, value)
            
            if split_key is not None:
                node.keys.insert(i, split_key)
                node.values.insert(i, split_val)
                node.children.insert(i + 1, split_right)
        
        # Xử lý tràn node (Overflow) với giới hạn bậc của cây
        if len(node.keys) > self.order - 1:
            mid = 1 
            promoted_key = node.keys[mid]
            promoted_val = node.values[mid]
            
            new_right = BTreeNode(leaf=node.leaf)
            new_right.keys = node.keys[mid+1:]      
            new_right.values = node.values[mid+1:]
            
            if not node.leaf:
                new_right.children = node.children[mid+1:]
                node.children = node.children[:mid+1]
                
            node.keys = node.keys[:mid]
            node.values = node.values[:mid]
            
            return node, promoted_key, promoted_val, new_right
        
        return node, None, None, None

    def search(self, key: str):
        """Truy xuất danh sách sinh viên theo khóa."""
        return self._search_node(self.root, key)

    def _search_node(self, node: BTreeNode, key: str):
        """Hàm đệ quy tìm kiếm khóa trong các node."""
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
            
        if i < len(node.keys) and key == node.keys[i]:
            return node.values[i] 
        elif node.leaf:
            return None
        else:
            return self._search_node(node.children[i], key)