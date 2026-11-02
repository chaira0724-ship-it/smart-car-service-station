import pymysql

# Pure-Python MySQL driver: mysqlclient needs C libraries that Vercel's build image lacks.
pymysql.install_as_MySQLdb()
