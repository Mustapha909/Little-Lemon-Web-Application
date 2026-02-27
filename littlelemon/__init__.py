# Use PyMySQL as a drop-in replacement for mysqlclient/MySQLdb.
# Fake the version so Django's version check passes (PyMySQL is compatible
# but reports its own version number, not MySQLdb's).
import pymysql
pymysql.version_info = (2, 2, 5, "final", None)
pymysql.install_as_MySQLdb()
