# Convenciones de base de datos

## Nomenclatura de Tablas
Con excepción de las variables tipo tabla y/o las tablas temporales, todas las tablas serán nombradas en minúsculas y de la siguiente forma: `objeto_contenido`

**Ejemplos:**
- Tabla que almacena los datos de una venta: `venta_datos`
- Tabla que almacena el detalle de una venta: `venta_detalle`
- Tabla que almacena los datos de los usuarios: `usuario_datos`
- Tabla que almacena la relación entre usuarios y permisos: `usuario_permiso`

1. **El Objeto siempre se conjuga en singular.**
2. **La Propiedad siempre se conjuga en singular, con excepción de la palabra `datos`.**
3. **Sin excepción el nombre de una tabla no puede superar más de dos palabras.**

## Nomenclatura de Columnas
Todas las columnas sin excepción serán nombradas siempre en minúsculas y de la siguiente forma: `tabla_propiedad`

**Ejemplos:**
- Id interno (numérico) de la tabla `documento_datos`: `documento_datos_id`
- Id externo (`uniqueidentifier`) de la tabla `documento_datos`: `documento_datos_key`
- Nombre del documento de la tabla `documento_datos`: `documento_datos_nombre`
- Id interno del usuario que creó el registro en la tabla `documento_datos`: `usuario_datos_idreg`
- Id interno del último usuario que modificó el registro en la tabla `documento_datos`: `usuario_datos_idmod`
- Nombre de la columna que indica si el registro de la tabla `documento_datos` ha sido borrado: `documento_datos_borrado`
- Nombre de la columna que indica si el registro de la tabla `documento_datos` se encuentra activo: `documento_datos_activo`

1. **Sin excepción, todas las tablas deben llevar una columna para identificar si el registro se encuentra borrado.**

## Uso de Esquemas
Con la finalidad de gestionar las diferentes versiones de una plataforma y evitar cualquier afectación a la versión estable, todos los elementos con excepción de las tablas (ej. procedimientos almacenados, funciones y vistas) son aglomerados bajo un mismo esquema.

**Ejemplos:**
- Vista que formatea los datos de un usuario para la primera versión de la aplicación móvil: `app1.vwUsuarioDatos`
- Procedimiento que registra un usuario para la segunda versión del sitio web: `web2.SP_USUARIO_INSERTA`
- Función que calcula el código EAN13: `dbo.FN_EAN13_GENERA`

1. **`dbo` es usado para cualquier objeto que no está asociado con una plataforma o con mantenimiento.**

## Nomenclatura de Esquemas
Todos los objetos sin excepción serán nombrados en minúsculas de la siguiente forma: `Nombre de la Plataforma + Número de Versión`

**Ejemplos:**
- Esquema para la aplicación móvil: `app1`
- Esquema para la plataforma web: `web1`
- Esquema para el panel de control: `adm1`
- Esquema para motor de envío de correos electrónicos: `san1` (servicio de administración de notificaciones).
- Esquema para objetos usados en tareas de mantenimiento: `mto`.

1. **`mto` al no tratarse de una plataforma no lleva número de versión.**

## Nomenclatura de Procedimientos Almacenados
Todos los objetos sin excepción serán nombrados usando el estándar `SCREAMING_SNAKE_CASE` y de la siguiente forma: `SP_OBJETO_ACCIÓN`

**Ejemplos:**
- Creación de un usuario: `SP_USUARIO_INSERTA`
- Actualización de un usuario: `SP_USUARIO_ACTUALIZA`
- Eliminación de un usuario: `SP_USUARIO_ELIMINA`
- Listado de los usuarios: `SP_USUARIO_LISTA`
- Búsqueda de un usuario: `SP_USUARIO_BUSCA`
- Obtención de un usuario por ID: `SP_USUARIO_ENCUENTRA`

1. **Los nombres de los objetos son precedidos por la palabra `SP`.**
2. **El Objeto siempre se conjuga en singular.**
3. **La Acción siempre se conjuga en singular y no se limita a una sola palabra.**

## Nomenclatura de Funciones
Todos los objetos sin excepción serán nombrados usando el estándar `SCREAMING_SNAKE_CASE` y en mayúsculas: `FN_OBJETO_ACCIÓN`

**Ejemplos:**
- Función para convertir una fecha a texto: `FN_FECHA_CONVIERTE_TEXTO`
- Función para calcular el código EAN13: `FN_EAN13_GENERA`

1. **Los nombres de los objetos son precedidos por la palabra `FN`.**
2. **El Objeto siempre se conjuga en singular.**
3. **La Acción siempre se conjuga en singular y no se limita a una sola palabra.**

## Nomenclatura de Vistas
Todos los objetos sin excepción serán nombrados usando **Lower Camel Case** de la siguiente forma: `vwObjetoPropiedad`

**Ejemplos:**
- Vista para formatear los datos de una venta: `vwVentaDatos`
- Vista para formatear el detalle de una venta: `vwVentaDetalle`
- Vista para formatear los datos de un usuario: `vwUsuarioDatos`
- Vista para formatear la relación entre usuarios y permisos: `vwUsuarioPermiso`

1. **Los nombres de los objetos son precedidos por `vw`.**
2. **El Objeto siempre se conjuga en singular.**
3. **La Propiedad siempre se conjuga en singular, con excepción de la palabra `datos`.**
4. **Sin excepción tanto el Objeto como la Propiedad están limitados a una palabra respectivamente.**

## Tipos de Datos
- Sin excepción alguna el tipo de dato `TinyInt` no debe ser utilizado.
- Sin excepción todas las tablas deben tener una llave primaria numérica y una llave única tipo `UniqueIdentifier`, siendo esta última la que será expuesta como ID.
- Con excepción de que el requerimiento lo indique, siempre se deberán almacenar las fechas y horas en columnas por separado (una para la fecha y otra para la hora).
- Los valores booleanos se almacenan como `bit`.
- Salvo que expresamente lo indique el requerimiento, los valores decimales se almacenan usando `money` como tipo de dato.

## Nomenclatura de Variables & Cursores
Todas las variables sin excepción serán nombradas usando **Lower Camel Case**: `@objetoPropiedad`

**Ejemplos:**
- Id de un cliente: `@clienteId`
- Nombre/tamaño de un documento: `@documentoNombre`

Los cursores se nombran usando **Lower Camel Case** y el prefijo `cur`: `curObjeto`

**Ejemplos:**
- Cursor de usuarios: `curUsuarios`
- Cursor de sucursales: `curSucursales`

## Nomenclatura de Tablas Temporales
Las variables tipo tabla se nombran usando **Lower Camel Case** y el prefijo `tbl`: `@tblObjetoContenido`

**Ejemplo:**
- Variable tabla que almacena temporalmente los datos de los usuarios: `@tblUsuarioDatos`

Todas las tablas temporales físicas o de memoria serán nombradas en minúsculas anteponiendo el prefijo `tmp`: `tmp_objeto_contenido`

**Ejemplos:**
- Tabla de carga de usuarios del sistema anterior: `tmp_usuario_datos_epicor`
- Tabla de respaldo de los usuarios antes de una modificación: `tmp_usuario_datos_20200201`

## Consideraciones
- Todas las tablas sin excepción deben ser incluidas en los diagramas de la base de datos.
- Todas las relaciones con otras tablas deben ser registradas como llaves extranjeras (foreign keys).
- Todas las consultas deben ser analizadas con el Estimador de Plan de Ejecución y deben ser creados los índices requeridos.
- Todas las consultas sin excepción siempre deben llevar el operador `WITH (NOLOCK)` (`WITH_NOLOCK`).
- Todas las operaciones (funciones o procedimientos almacenados) del esquema `mto` deben requerir una transacción para su ejecución.
