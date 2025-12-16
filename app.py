
# app.py
from flask import Flask, request, jsonify, render_template
from data import bst  # bst đã được khởi tạo và có dữ liệu mẫu

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('bst_visual.html')

@app.route('/list')
def list_view():
    return render_template('list_view.html')

@app.route('/api/customers')
def api_customers():
    return jsonify(bst.get_all_customers_inorder())

@app.route('/tree_data')
def tree_data():
    return jsonify(bst.get_tree_json())

@app.route('/add', methods=['POST'])
def add():
    prefix = request.form['prefix']
    ten_kh = request.form['ten_kh']
    sdt = request.form['sdt']
    ma_kh = bst._generate_new_ma(prefix)
    _, snapshots = bst.insert(ma_kh, ten_kh, sdt)
    return jsonify({"new_ma_kh": ma_kh, "snapshots": snapshots})

@app.route('/update', methods=['POST'])
def update():
    ma_kh = request.form['ma_kh']
    ten_kh = request.form.get('ten_kh', '')
    sdt = request.form.get('sdt', '')
    _, snapshots = bst.insert(ma_kh, ten_kh, sdt)  # insert sẽ tự cập nhật nếu tồn tại
    return jsonify({"snapshots": snapshots})

@app.route('/search')
def search():
    ma = request.args.get('ma_kh', '').upper()
    node, snapshots = bst.search(ma)
    return jsonify({
        "found": node is not None,
        "customer": node.to_dict() if node else None,
        "snapshots": snapshots
    })

@app.route('/delete', methods=['POST'])
def delete():
    ma = request.form['ma_kh']
    snapshots = bst.delete_node(ma)
    return jsonify({"snapshots": snapshots})

if __name__ == '__main__':
    print(">>> BST Customer Manager đang chạy tại http://127.0.0.1:5000/")
    print(">>> Có 2 view: / (Animation) và /list (Bảng)")
    app.run(debug=True, port=5000)