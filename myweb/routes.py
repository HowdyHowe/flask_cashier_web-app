from myweb import app
from flask import request, redirect, render_template, url_for, session
from datetime import timedelta, datetime
from flask_mysqldb import MySQL

admin = "admin"
pw = "12345"

# session
app.secret_key = "112233"
app.config['SECRET_KEY'] = '@#$123456&*()'
app.permanent_session_lifetime = timedelta(minutes=5)

# database configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'kasir'
mysql = MySQL(app)

# --------------------------------------------------------------------------------------------------

@app.route("/")
def passroute():
    return redirect(url_for("login"))

@app.route("/loginpage", methods = ["POST", "GET"])
def login():
    if request.method == "POST":
        id = request.form["input-id"]
        password = request.form["input-password"]
        if id == admin:
            if password == pw:
                session.permanent = True
                session['id'] = id
                return redirect(url_for("mainpage"))
            else:
                psn = "ID atau Password anda salah!"
                return render_template("loginpage.html", psn=psn)
        else:
            psn = "ID atau Password anda salah!"
            return render_template("loginpage.html", psn=psn)
    else:
        if 'id' in session:
            return redirect(url_for("mainpage"))
        else:
            return render_template("loginpage.html")

@app.route("/mainpage")
def mainpage():
    if 'id' in session:
        return render_template("main_page.html")
    else:
        return redirect(url_for("login"))

# tentang kasir --------------------------
@app.route("/kasir", methods = ["POST", "GET"])
def kasir():
    if 'id' in session:
        if request.method == "POST":
            cur = mysql.connection.cursor()
            cur.execute("SELECT * FROM data_produk")
            data = cur.fetchall()
            cur.execute("SELECT * FROM checkout")
            keranjang = cur.fetchall()
            return redirect(url_for("kasir", data=data, keranjang=keranjang))
        else:
            cur = mysql.connection.cursor()
            cur.execute("SELECT * FROM data_produk")
            data = cur.fetchall()
            cur.execute("SELECT * FROM checkout")
            keranjang = cur.fetchall()
            if keranjang == None:
                pass
            else:
                total = []
                for i in range(len(keranjang)):
                    hasil = int(keranjang[i][3])
                    total.append(hasil)
                hasil = sum(total)
            return render_template("kasir.html", data=data, keranjang=keranjang, hasil=hasil)
    else:
        return redirect(url_for("login"))

@app.route("/passkasir", methods = ["POST"])
def passkasir():
    if 'id' in session:
        if request.method == "POST":
            cur = mysql.connection.cursor()
            np = request.form['nama-barang']
            barang = request.form['id-barang']
            kuantity = request.form['id-kuantity']
            cur.execute("SELECT Harga FROM data_produk WHERE id_DP = %s", (barang))
            data_harga = cur.fetchone()
            x = data_harga[0]
            total = int(x) * int(kuantity)
            cur.execute("INSERT INTO checkout (barang, kuantitas, total, id_DP) VALUES (%s, %s, %s, %s)", (np, kuantity, total, barang))
            mysql.connection.commit()
            return redirect(url_for("kasir"))
        else:
            return redirect(url_for("kasir"))
    else:
        return redirect(url_for("login"))

@app.route("/checkout", methods = ["POST", "GET"])
def checkout():
    if 'id' in session:
        if request.method == "POST":
            cur = mysql.connection.cursor()
            cur.execute("SELECT * FROM checkout")
            data = cur.fetchall()
            tanggal = datetime.now()
            for i in range(len(data)):
                barang = data[i][1]
                kuantitas = data[i][2]
                total = data[i][3]
                id = data[i][4]
                cur.execute("SELECT Stok FROM data_produk WHERE id_DP = %s", (str(id)))
                x = cur.fetchone()
                jumlah = x[0]
                sisa = int(jumlah) - int(kuantitas)
                cur.execute("UPDATE data_produk SET stok = %s WHERE Nama_produk = %s", (sisa, barang))
                cur.execute("INSERT INTO riwayat_penjualan (Tanggal, Produk, Kuantitas, Total) VALUES (%s, %s, %s, %s)", (tanggal, barang, kuantitas, total))
                cur.execute("DELETE FROM checkout")
                mysql.connection.commit()
            return redirect(url_for("kasir"))
        else:
            return redirect(url_for("kasir"))
    else:
        return redirect(url_for("login"))

@app.route("/deletecheckout", methods = ["POST", "GET"])
def deletecheckout():
    if 'id' in session:
        if request.method == "POST":
            cur = mysql.connection.cursor()
            cur.execute("DELETE FROM checkout")
            mysql.connection.commit()
            return redirect(url_for("kasir"))
        else:
            return redirect(url_for("kasir"))
    else:
        return redirect(url_for("login"))
# --------------------------------------------------

# tentang data produk ---------------------------------------------
@app.route("/dataproduk", methods = ["POST", "GET"])
def dataproduk():
    if 'id' in session:
        if request.method == 'POST':
            nama_produk = request.form['input-np']
            stok = request.form['input-stok']
            harga = request.form['input-harga']
            cur = mysql.connection.cursor()
            cur.execute("INSERT INTO data_produk (Nama_produk, Stok, Harga) VALUES (%s, %s, %s)", (nama_produk, stok, harga))
            mysql.connection.commit()
            cur = mysql.connection.cursor()
            cur.execute("SELECT * FROM data_produk")
            data = cur.fetchall()
            psn = "Data telah ditambahkan."
            return redirect(url_for("dataproduk", data=data, psn=psn))
        else:
            cur = mysql.connection.cursor()
            cur.execute("SELECT * FROM data_produk")
            data = cur.fetchall()
            psn = None
            return render_template("data_produk.html", data=data)
    else:
        return redirect(url_for("login"))

@app.route("/updateproduk", methods = ["POST"])
def updateproduk():
    id = request.form['id-barang']
    np = request.form['edit-input-np']
    stok = request.form['edit-input-stok']
    harga = request.form['edit-input-harga']
    cur = mysql.connection.cursor()
    cur.execute("UPDATE data_produk SET Nama_produk = %s, Stok = %s, Harga = %s WHERE id_DP = %s", (np, stok, harga, id))
    mysql.connection.commit()
    psn = "Data telah diperbaharui"
    return redirect(url_for("dataproduk", psn=psn))

@app.route("/deleteproduk", methods=["POST"])
def deleteproduk():
    id = request.form['id-delete']
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM data_produk WHERE id_DP = %s", (id))
    mysql.connection.commit()
    psn = "Data telah dihapus."
    return redirect(url_for("dataproduk", psn=psn))
# ---------------------------------------------------------------------

@app.route("/riwayatpenjualan", methods = ["POST", "GET"])
def riwayatpenjualan():
    if 'id' in session:
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM riwayat_penjualan")
        data = cur.fetchall()
        return render_template("riwayat_penjualan.html", data=data)
    else:
        return redirect(url_for("login"))

@app.route("/deleterp", methods = ["POST", "GET"])
def deleterp():
    if 'id' in session:
        if request.method == "POST":
            cur = mysql.connection.cursor()
            cur.execute("DELETE FROM riwayat_penjualan")
            mysql.connection.commit()
            return redirect(url_for("riwayatpenjualan"))
        else:
            return redirect(url_for("riwayatpenjualan"))
    else:
        return redirect(url_for("login"))

@app.route("/logout")
def logout():
    session.pop('id', None)
    return redirect(url_for('login'))
