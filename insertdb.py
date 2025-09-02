import mysql.connector

mydb = mysql.connector.connect(
  host="localhost",
  user="root",
  password="",
  # database="Kasir" # <---- dibuka jika sudah membuat database
)

mycursor = mydb.cursor()

# create database
# mycursor.execute("CREATE DATABASE Kasir;")

# create table data produk jika sudah membuat database dan menghapus comment di bagaian database diatas
# mycursor.execute("CREATE TABLE data_produk (id_DP int NOT NULL AUTO_INCREMENT PRIMARY KEY, Nama_produk VARCHAR(255), Stok VARCHAR(255), Harga VARCHAR(255))")

# create table riwayat penjualan
# mycursor.execute("CREATE TABLE riwayat_penjualan (No_RP int NOT NULL AUTO_INCREMENT PRIMARY KEY, Tanggal VARCHAR(255), Produk VARCHAR(255), Kuantitas VARCHAR(255), Total VARCHAR(255))")

# create table checkout
# mycursor.execute("CREATE TABLE checkout (No int NOT NULL AUTO_INCREMENT PRIMARY KEY, barang VARCHAR(255), kuantitas VARCHAR(255), total VARCHAR(255), id_DP int)")
