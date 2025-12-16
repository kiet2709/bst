# bst.py
import hashlib
from typing import Optional, List, Tuple, Dict, Any

SERIAL_COUNTERS = {
    "CRM": 1, "HRM": 1, "DEV": 1, "ACC": 1, "MKT": 1, "BOD": 1
}

class CustomerNode:
    def __init__(self, ma_kh: str, ten_kh: str, sdt: str):
        self.ma_kh = ma_kh.upper().strip()
        self.ten_kh = ten_kh.strip()
        self.sdt = sdt.strip()
        self.key = self._hash(self.ma_kh)
        self.left: Optional['CustomerNode'] = None
        self.right: Optional['CustomerNode'] = None

    @staticmethod
    def _hash(ma_kh: str) -> int:
        return int(hashlib.sha256(ma_kh.encode()).hexdigest(), 16) & 0xFFFFFFFF

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ma_kh": self.ma_kh,
            "ten_kh": self.ten_kh,
            "sdt": self.sdt,
            "key": self.key
        }

class CustomerBST:
    def __init__(self):
        self.root: Optional[CustomerNode] = None

    def _compare(self, key1: int, ma1: str, key2: int, ma2: str) -> int:
        if key1 < key2: return -1
        elif key1 > key2: return 1
        else:
            return -1 if ma1 < ma2 else (1 if ma1 > ma2 else 0)

    def _generate_new_ma(self, prefix: str) -> str:
        global SERIAL_COUNTERS
        prefix = prefix.upper().strip()
        if prefix not in SERIAL_COUNTERS:
            SERIAL_COUNTERS[prefix] = 1
        serial = SERIAL_COUNTERS[prefix]
        while True:
            ma_kh = f"{prefix}-{serial:04d}"
            if not self.search(ma_kh, capture_steps=False)[0]:
                SERIAL_COUNTERS[prefix] = serial + 1
                return ma_kh
            serial += 1

    def _capture_snapshot(self, current_node: Optional[CustomerNode], action: str, path: List[CustomerNode]) -> Dict[str, Any]:
        path_keys = [n.key for n in path if n]
        current_key = current_node.key if current_node else (path_keys[-1] if path_keys else None)
        return {
            "tree": self.get_tree_json(),
            "path": path_keys,
            "highlight_key": current_key,
            "action": action
        }

    def insert(self, ma_kh: str, ten_kh: str, sdt: str) -> Tuple[str, List[Dict[str, Any]]]:
        ma_kh = ma_kh.upper().strip()
        new_key = CustomerNode._hash(ma_kh)
        snapshots: List[Dict[str, Any]] = []

        if not self.root:
            self.root = CustomerNode(ma_kh, ten_kh, sdt)
            snapshots.append(self._capture_snapshot(self.root, f"Thêm {ma_kh} (ROOT)", [self.root]))
            return ma_kh, snapshots

        curr = self.root
        path = []
        while True:
            snapshots.append(self._capture_snapshot(curr, f"So sánh {ma_kh} ({new_key}) vs {curr.ma_kh} ({curr.key})", path + [curr]))
            comp = self._compare(new_key, ma_kh, curr.key, curr.ma_kh)
            path.append(curr)

            if comp == 0:
                curr.ten_kh = ten_kh
                curr.sdt = sdt
                snapshots.append(self._capture_snapshot(curr, f"Cập nhật {ma_kh}", path))
                return ma_kh, snapshots
            elif comp == -1:
                if not curr.left:
                    curr.left = CustomerNode(ma_kh, ten_kh, sdt)
                    path.append(curr.left)
                    snapshots.append(self._capture_snapshot(curr.left, f"Thêm {ma_kh} bên TRÁI", path))
                    return ma_kh, snapshots
                curr = curr.left
            else:
                if not curr.right:
                    curr.right = CustomerNode(ma_kh, ten_kh, sdt)
                    path.append(curr.right)
                    snapshots.append(self._capture_snapshot(curr.right, f"Thêm {ma_kh} bên PHẢI", path))
                    return ma_kh, snapshots
                curr = curr.right

    def search(self, ma_kh: str, capture_steps: bool = True) -> Tuple[Optional[CustomerNode], List[Dict[str, Any]]]:
        ma_kh = ma_kh.upper().strip()
        search_key = CustomerNode._hash(ma_kh)
        curr = self.root
        path = []
        snapshots: List[Dict[str, Any]] = []

        while curr:
            path.append(curr)
            if capture_steps:
                snapshots.append(self._capture_snapshot(curr, f"So sánh {ma_kh} ({search_key}) vs {curr.ma_kh} ({curr.key})", path))

            comp = self._compare(search_key, ma_kh, curr.key, curr.ma_kh)
            if comp == 0:
                if capture_steps:
                    snapshots.append(self._capture_snapshot(curr, f"TÌM THẤY {ma_kh}!", path))
                return curr, snapshots if capture_steps else path
            curr = curr.left if comp == -1 else curr.right

        if capture_steps:
            snapshots.append(self._capture_snapshot(None, f"KHÔNG TÌM THẤY {ma_kh}", path))
        return None, snapshots if capture_steps else path

    def _min_value_node(self, node: CustomerNode) -> CustomerNode:
        while node.left:
            node = node.left
        return node

    def delete_node(self, ma_kh: str) -> List[Dict[str, Any]]:
        node, search_snaps = self.search(ma_kh, capture_steps=True)
        if not node:
            return search_snaps

        snapshots = search_snaps[:-1]
        self.root = self._delete_recursive(self.root, ma_kh, snapshots)
        snapshots.append(self._capture_snapshot(None, f"Xóa hoàn tất {ma_kh}", []))
        return snapshots

    def _delete_recursive(self, root: Optional[CustomerNode], ma_kh: str, snapshots: List[Dict[str, Any]]) -> Optional[CustomerNode]:
        if not root:
            return root
        del_key = CustomerNode._hash(ma_kh)
        comp = self._compare(del_key, ma_kh, root.key, root.ma_kh)

        if comp == -1:
            snapshots.append(self._capture_snapshot(root, "Tìm xóa → đi TRÁI", []))
            root.left = self._delete_recursive(root.left, ma_kh, snapshots)
        elif comp == 1:
            snapshots.append(self._capture_snapshot(root, "Tìm xóa → đi PHẢI", []))
            root.right = self._delete_recursive(root.right, ma_kh, snapshots)
        else:
            snapshots.append(self._capture_snapshot(root, f"Tìm thấy {ma_kh}, đang xóa...", []))

            if not root.left:
                snapshots.append(self._capture_snapshot(root, f"Xóa lá / 1 con phải", []))
                return root.right
            if not root.right:
                snapshots.append(self._capture_snapshot(root, f"Xóa 1 con trái", []))
                return root.left

            snapshots.append(self._capture_snapshot(root, "Có 2 con → tìm Successor", []))
            temp = self._min_value_node(root.right)
            snapshots.append(self._capture_snapshot(temp, f"Copy dữ liệu từ {temp.ma_kh}", []))
            root.ma_kh = temp.ma_kh
            root.key = temp.key
            root.ten_kh = temp.ten_kh
            root.sdt = temp.sdt
            snapshots.append(self._capture_snapshot(root, f"Xóa Successor {temp.ma_kh}", []))
            root.right = self._delete_recursive(root.right, temp.ma_kh, snapshots)
        return root

    def get_tree_json(self) -> Optional[Dict]:
        if not self.root:
            return None

        def build(node: Optional[CustomerNode]) -> Dict:
            if not node:
                return {"name": "HIDDEN", "hidden": True}
            data = {
                "name": node.ma_kh,
                "key": node.key,
                "info": f"{node.ten_kh}\n{node.sdt}",
                "hidden": False,
                "children": []
            }
            if node.left or node.right:
                data["children"].append(build(node.left))
                data["children"].append(build(node.right))
            return data
        return build(self.root)

    def get_all_customers_inorder(self) -> List[Dict[str, Any]]:
        result: List[Dict[str, Any]] = []
        def inorder(node: Optional[CustomerNode]):
            if node:
                inorder(node.left)
                result.append(node.to_dict())
                inorder(node.right)
        inorder(self.root)
        return result