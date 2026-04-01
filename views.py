"""
views.py
Quản lý giao diện người dùng bằng thư viện Tkinter.
Cung cấp các thao tác CRUD và trực quan hóa cấu trúc B-Tree.
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from models import Student, BTree

class StudentApp(tk.Tk):
    """Lớp ứng dụng chính chứa toàn bộ logic giao diện."""
    
    def __init__(self):
        super().__init__()
        self.title("Ứng dụng Quản lý Sinh viên (B-Tree Index)")
        self.geometry("1100x650")
        self.configure(padx=10, pady=10)

        self.students = {}  
        self.id_tree = BTree(order=3)
        self.name_tree = BTree(order=3)

        self._build_ui()

    def _build_ui(self):
        """Khởi tạo và sắp xếp các thành phần giao diện."""
        left_frame = ttk.LabelFrame(self, text="Thao tác & Bảng gốc", width=400)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        # Khung nhập liệu
        form_frame = ttk.Frame(left_frame)
        form_frame.pack(pady=10, padx=10, fill=tk.X)

        ttk.Label(form_frame, text="Mã SV:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.ent_id = ttk.Entry(form_frame, width=25)
        self.ent_id.grid(row=0, column=1, pady=2, padx=5)

        ttk.Label(form_frame, text="Họ Tên:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.ent_name = ttk.Entry(form_frame, width=25)
        self.ent_name.grid(row=1, column=1, pady=2, padx=5)

        ttk.Label(form_frame, text="Giới tính:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.cb_gender = ttk.Combobox(form_frame, values=["Nam", "Nữ", "Khác"], width=22, state="readonly")
        self.cb_gender.grid(row=2, column=1, pady=2, padx=5)
        self.cb_gender.current(0)

        # Khung nút chức năng
        btn_frame = ttk.Frame(left_frame)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="Thêm", command=self.add_student).grid(row=0, column=0, padx=2)
        ttk.Button(btn_frame, text="Xóa Dòng Chọn", command=self.delete_student).grid(row=0, column=1, padx=2)
        
        # Khung tìm kiếm
        search_frame = ttk.LabelFrame(left_frame, text="Tìm kiếm qua Index")
        search_frame.pack(pady=5, padx=10, fill=tk.X)
        
        ttk.Button(search_frame, text="Tìm Mã SV", command=self.search_by_id, width=12).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(search_frame, text="Tìm Họ Tên", command=self.search_by_name, width=12).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(search_frame, text="Tất cả", command=self.refresh_table, width=8).pack(side=tk.RIGHT, padx=5, pady=5)

        # Bảng hiển thị dữ liệu
        tree_frame = ttk.Frame(left_frame)
        tree_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        columns = ("Mã SV", "Họ Tên", "Giới tính")
        self.treeview = self._create_scrollable_widget(
            tree_frame, ttk.Treeview, 
            columns=columns, show="headings", height=18
        )

        self.treeview.heading("Mã SV", text="Mã SV")
        self.treeview.column("Mã SV", width=90, minwidth=90)

        self.treeview.heading("Họ Tên", text="Họ Tên")
        self.treeview.column("Họ Tên", width=220, minwidth=200) 

        self.treeview.heading("Giới tính", text="Giới tính")
        self.treeview.column("Giới tính", width=80, minwidth=80)

        # Khung hiển thị B-Tree
        right_frame = ttk.LabelFrame(self, text="Chỉ mục B-Tree (Index)")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.notebook = ttk.Notebook(right_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Tab Tree Mã SV
        self.tab_id = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_id, text="Cây Index (Mã SV)")
        self.canvas_id = self._create_scrollable_widget(self.tab_id, tk.Canvas, bg="white")

        # Tab Tree Họ Tên
        self.tab_name = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_name, text="Cây Index (Họ Tên)")
        self.canvas_name = self._create_scrollable_widget(self.tab_name, tk.Canvas, bg="white")

    def _create_scrollable_widget(self, parent, widget_class, **kwargs):
        """Tạo bất kỳ Widget nào (Canvas, Treeview...) có hỗ trợ thanh cuộn ngang/dọc."""
        scroll_y = tk.Scrollbar(parent, orient="vertical")
        scroll_x = tk.Scrollbar(parent, orient="horizontal")
        
        # Khởi tạo widget và truyền luôn lệnh cuộn vào
        widget = widget_class(parent, yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set, **kwargs)
        
        # Cấu hình thanh cuộn điều khiển widget
        scroll_y.config(command=widget.yview)
        scroll_x.config(command=widget.xview)
        
        # Sắp xếp lên màn hình
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        return widget

    def add_student(self):
        """Xử lý logic thêm sinh viên mới."""
        s_id = self.ent_id.get().strip()
        name = self.ent_name.get().strip()
        gender = self.cb_gender.get()

        if not s_id or not name:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập đủ Mã SV và Họ Tên!")
            return
            
        if s_id in self.students:
            messagebox.showwarning("Cảnh báo", "Mã SV đã tồn tại! Vui lòng nhập mã khác.")
            return

        student = Student(s_id, name, gender)
        self.students[s_id] = student
        
        self.rebuild_trees()
        self.refresh_table()
        
        self.ent_id.delete(0, tk.END)
        self.ent_name.delete(0, tk.END)

    def delete_student(self):
        """Xử lý logic xóa sinh viên đang được chọn trên bảng."""
        selected = self.treeview.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn 1 sinh viên trên bảng để xóa!")
            return
            
        item = self.treeview.item(selected[0])
        s_id = item['text'] or str(item['values'][0])
        
        if s_id in self.students:
            del self.students[s_id]
            self.rebuild_trees()
            self.refresh_table()
            messagebox.showinfo("Thành công", f"Đã xóa sinh viên mã {s_id}")
        else:
            messagebox.showerror("Lỗi", f"Không tìm thấy sinh viên mã '{s_id}' trong hệ thống!")

    def search_by_id(self):
        """Tra cứu sinh viên theo Mã SV."""
        s_id = simpledialog.askstring("Tìm kiếm", "Nhập Mã SV cần tìm:", parent=self)
        if not s_id: return
        
        s_id = s_id.strip()
        result_list = self.id_tree.search(s_id)
        self._show_search_result(result_list, f"Mã SV = {s_id}")

    def search_by_name(self):
        """Tra cứu sinh viên theo Họ Tên."""
        name = simpledialog.askstring("Tìm kiếm", "Nhập Họ Tên cần tìm:", parent=self)
        if not name: return
        
        name = name.strip()
        result_list = self.name_tree.search(name)
        self._show_search_result(result_list, f"Họ Tên = {name}")

    def _show_search_result(self, result_list, query_info):
        """Cập nhật bảng hiển thị kết quả tìm kiếm."""
        if not result_list:
            messagebox.showinfo("Kết quả", f"Không tìm thấy dữ liệu cho '{query_info}' trong Index!")
            return
            
        for row in self.treeview.get_children():
            self.treeview.delete(row)
            
        for st in result_list:
            self.treeview.insert("", tk.END, text=st.student_id, values=(st.student_id, st.name, st.gender))
            
        self.title(f"Ứng dụng Quản lý Sinh viên - Đang lọc: {query_info} ({len(result_list)} kết quả)")

    def rebuild_trees(self):
        """Tái tạo lại dữ liệu cho cây chỉ mục."""
        self.id_tree = BTree(order=3)
        self.name_tree = BTree(order=3)
        
        for s_id, student in self.students.items():
            self.id_tree.insert(s_id, student)
            self.name_tree.insert(student.name, student)
            
        self.draw_trees()

    def refresh_table(self):
        """Làm mới toàn bộ dữ liệu trên bảng."""
        for row in self.treeview.get_children():
            self.treeview.delete(row)
            
        for s_id, student in self.students.items():
            self.treeview.insert("", tk.END, text=student.student_id, values=(student.student_id, student.name, student.gender))
        
        self.title("Ứng dụng Quản lý Sinh viên (B-Tree Index)")

    # ================= KHỐI LỆNH TRỰC QUAN HÓA B-TREE =================

    def get_subtree_width(self, node):
        """Tính toán không gian chiều rộng cần thiết để vẽ nhánh cây."""
        if not node: return 0
        
        keys_str = " | ".join(str(k) for k in node.keys)
        box_width = max(60, len(keys_str) * 8) + 40
        
        if node.leaf:
            return box_width
            
        children_width = sum(self.get_subtree_width(child) for child in node.children)
        return max(box_width, children_width)

    def draw_trees(self):
        """Điều phối quá trình vẽ dữ liệu B-Tree lên Canvas."""
        self.canvas_id.delete("all")
        self.canvas_name.delete("all")
        
        if not self.students:
            return

        id_width = self.get_subtree_width(self.id_tree.root)
        name_width = self.get_subtree_width(self.name_tree.root)
        
        MIN_WIDTH = 800
        start_x_id = max(id_width, MIN_WIDTH) / 2
        start_x_name = max(name_width, MIN_WIDTH) / 2

        self._draw_node_dynamic(self.canvas_id, self.id_tree.root, x=start_x_id, y=50)
        self._draw_node_dynamic(self.canvas_name, self.name_tree.root, x=start_x_name, y=50)
        
        bbox_id = self.canvas_id.bbox("all")
        bbox_name = self.canvas_name.bbox("all")

        if bbox_id:
            self.canvas_id.config(scrollregion=(0, 0, max(MIN_WIDTH, bbox_id[2] + 50), max(600, bbox_id[3] + 50)))
            
        if bbox_name:
            self.canvas_name.config(scrollregion=(0, 0, max(MIN_WIDTH, bbox_name[2] + 50), max(600, bbox_name[3] + 50)))

    def _draw_node_dynamic(self, canvas, node, x, y):
        """Vẽ node và các liên kết dựa trên tọa độ được cấp phát."""
        if not node: return
        
        keys_str = " | ".join(str(k) for k in node.keys)
        box_width = max(60, len(keys_str) * 8)
        box_height = 30
        
        canvas.create_rectangle(x - box_width/2, y - box_height/2, 
                                x + box_width/2, y + box_height/2, 
                                fill="#dcedc1", outline="#86af49")
        canvas.create_text(x, y, text=keys_str, font=("Arial", 10, "bold"))

        if not node.leaf:
            total_children_width = sum(self.get_subtree_width(child) for child in node.children)
            current_x = x - (total_children_width / 2)
            
            for child in node.children:
                child_width = self.get_subtree_width(child)
                child_x = current_x + (child_width / 2)
                child_y = y + 80
                
                canvas.create_line(x, y + box_height/2, child_x, child_y - box_height/2, fill="#555")
                self._draw_node_dynamic(canvas, child, child_x, child_y)
                
                current_x += child_width