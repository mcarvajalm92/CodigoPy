import pyodbc

print("=" * 60)
print("CINE STREAM PLUS - CONEXIÓN A BASE DE DATOS")
print("=" * 60)

# TUS CREDENCIALES
SERVIDOR = "localhost,32768"
BASE_DATOS = "Cine Stream Plus"
USUARIO = "sa"
CONTRASEÑA = "paanssy1234$"  # Tu contraseña

print(f"📍 Servidor: {SERVIDOR}")
print(f"📁 Base de datos: {BASE_DATOS}")
print(f"👤 Usuario: {USUARIO}")
print()

def conectar_bd():
    """Conecta a la base de datos y retorna la conexión"""
    try:
        cadena = (
            "DRIVER={ODBC Driver 18 for SQL Server};"
            f"SERVER={SERVIDOR};"
            f"DATABASE={BASE_DATOS};"
            f"UID={USUARIO};"
            f"PWD={CONTRASEÑA};"
            "Encrypt=no;"
        )
        
        conexion = pyodbc.connect(cadena)
        print("✅ Conexión establecida correctamente")
        return conexion
        
    except pyodbc.Error as e:
        print(f"❌ Error de conexión: {e}")
        return None

def mostrar_menu():
    """Muestra el menú principal"""
    print("\n" + "=" * 50)
    print("CINE STREAM PLUS - MENÚ PRINCIPAL")
    print("=" * 50)
    print("1. Ver todas las tablas")
    print("2. Insertar nuevo usuario")
    print("3. Consultar usuarios")
    print("4. Top 3 usuarios con más reproducciones")
    print("5. Salir")
    print("-" * 50)

def ver_todas_tablas(conexion):
    """Muestra todas las tablas de la base de datos"""
    cursor = conexion.cursor()
    try:
        cursor.execute("""
            SELECT TABLE_NAME 
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_NAME
        """)
        
        print("\n📋 TABLAS EN LA BASE DE DATOS:")
        print("-" * 40)
        
        tablas = cursor.fetchall()
        for i, tabla in enumerate(tablas, 1):
            print(f"{i}. {tabla.TABLE_NAME}")
        
        return len(tablas)
        
    except Exception as e:
        print(f"Error: {e}")
        return 0
    finally:
        cursor.close()

def consultar_usuarios(conexion):
    """Muestra todos los usuarios"""
    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT USU_ID, USU_NOM, USU_EMA, USU_PAIS FROM USUARIO")
        
        print("\n👥 LISTA DE USUARIOS:")
        print("-" * 60)
        print(f"{'ID':<5} {'Nombre':<20} {'Email':<25} {'País':<10}")
        print("-" * 60)
        
        for fila in cursor.fetchall():
            print(f"{fila.USU_ID:<5} {fila.USU_NOM:<20} {fila.USU_EMA:<25} {fila.USU_PAIS:<10}")
        
        cursor.execute("SELECT COUNT(*) FROM USUARIO")
        total = cursor.fetchone()[0]
        print(f"\nTotal de usuarios: {total}")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cursor.close()

def top3_usuarios_reproducciones(conexion):
    """Muestra el top 3 de usuarios con más reproducciones"""
    cursor = conexion.cursor()
    try:
        query = """
        SELECT TOP 3 
            U.USU_ID,
            U.USU_NOM,
            COUNT(R.REP_ID1) AS Total_Reproducciones
        FROM USUARIO U
        LEFT JOIN REPRODUCCIÓN R ON U.USU_ID1 = R.USUARIO_USU_ID1
        WHERE R.REP_COMP = 'Sí' OR R.REP_COMP IS NULL
        GROUP BY U.USU_ID, U.USU_NOM
        ORDER BY Total_Reproducciones DESC;
        """
        
        cursor.execute(query)
        resultados = cursor.fetchall()
        
        print("\n🏆 TOP 3 USUARIOS CON MÁS REPRODUCCIONES")
        print("-" * 50)
        
        if resultados:
            for i, usuario in enumerate(resultados, 1):
                print(f"{i}. ID: {usuario[0]} | Nombre: {usuario[1]} | Reproducciones: {usuario[2]}")
        else:
            print("No hay datos de reproducciones aún.")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cursor.close()

def insertar_usuario(conexion):
    """Inserta un nuevo usuario"""
    print("\n➕ INSERTAR NUEVO USUARIO")
    print("-" * 30)
    
    try:
        # Solicitar datos
        nombre = input("Nombre: ")
        email = input("Email: ")
        pais = input("País: ")
        
        # Obtener el próximo ID
        cursor = conexion.cursor()
        cursor.execute("SELECT MAX(USU_ID) FROM USUARIO")
        max_id = cursor.fetchone()[0]
        nuevo_id = max_id + 1 if max_id else 1
        
        # Insertar
        cursor.execute(
            "INSERT INTO USUARIO (USU_ID, USU_NOM, USU_EMA, USU_PAIS, USU_CON, USU_FDNM, USU_FREG, USU_TSUS, USU_EST) "
            "VALUES (?, ?, ?, ?, 'temp123', '2000-01-01', GETDATE(), 'Básica', 'Activo')",
            nuevo_id, nombre, email, pais
        )
        
        conexion.commit()
        print(f"✅ Usuario insertado con ID: {nuevo_id}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        conexion.rollback()
    finally:
        cursor.close()

# PROGRAMA PRINCIPAL
def main():
    print("Iniciando conexión a la base de datos...")
    
    # Conectar
    conexion = conectar_bd()
    if not conexion:
        print("No se pudo conectar a la base de datos.")
        input("Presiona Enter para salir...")
        return
    
    # Menú principal
    while True:
        mostrar_menu()
        opcion = input("\nSelecciona una opción (1-5): ").strip()
        
        if opcion == '1':
            ver_todas_tablas(conexion)
        elif opcion == '2':
            insertar_usuario(conexion)
        elif opcion == '3':
            consultar_usuarios(conexion)
        elif opcion == '4':
            top3_usuarios_reproducciones(conexion)
        elif opcion == '5':
            print("\n¡Gracias por usar Cine Stream Plus! 👋")
            break
        else:
            print("❌ Opción no válida. Intenta de nuevo.")
        
        input("\nPresiona Enter para continuar...")
    
    # Cerrar conexión
    conexion.close()
    print("Conexión cerrada.")

# Punto de entrada
if __name__ == "__main__":
    main()