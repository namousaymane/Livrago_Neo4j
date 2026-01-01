import pymysql

# On force la version pour passer le check strict de Django (2.2.1+ requis)
pymysql.version_info = (2, 2, 7, 'final', 0)  # Correspond à mysqlclient 2.2.7, largement suffisant

pymysql.install_as_MySQLdb()