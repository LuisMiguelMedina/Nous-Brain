# Convención de Código (.NET)

## Nomenclatura de Variables
Todas las variables sin excepción (públicas y privadas) deben ser nombradas en inglés.

Todas las variables privadas sin excepción serán nombradas usando **Lower Camel Case**: `objetoPropiedad`

**Ejemplos:**
- ID de la clase documento: `documentId`
- Nombre del documento: `documentName`
- Id de un cliente: `customerId`

Todas las variables públicas sin excepción serán nombradas usando **Upper Camel Case**: `ObjetoPropiedad`

**Ejemplos:**
- ID de la clase documento: `DocumentID`
- Nombre del documento: `DocumentName`
- Id de un cliente: `CustomerID`
- Nótese que la palabra `ID` siempre va en mayúsculas.

## Nomenclatura de Clases
Todas las clases sin excepción deben ser escritas en inglés.

Todas las clases usadas para creación y actualización de datos, sin excepción, deben heredar de una clase **abstracta**, escritas en **Upper Camel Case** y nombradas así:
- `ObjetoBase` => `ObjetoUpdate` | `ObjetoInsert` | `ObjetoSubmit` (`Submit` se utiliza cuando la operación determina automáticamente si realiza una actualización o una creación).

**Ejemplos:**
- Entidad base para el manejo de usuarios: `UserBase`
- Creación de un usuario: `UserInsert`
- Actualización de un usuario: `UserUpdate`
- Creación y actualización de un usuario: `UserSubmit`

Todas las entidades usadas para eliminación, búsqueda o filtrado deben escribirse en **Upper Camel Case** y nombrarse respectivamente: `ObjetoDelete`, `ObjetoFind`, `ObjetoFilter`.

**Ejemplos:**
- Eliminación de un usuario: `UserDelete`
- Búsqueda por ID de un usuario: `UserFind`
- Listado y filtrado de resultados: `UserFilter`

## Estructura de Clases
Todas las clases son anidadas dentro del folder `Models`, dentro de un folder nombrado en plural que sugiere el contenido.

**Ejemplos:**
- `Models/Users/UserBase`
- `Models/Users/UserInsert`
- `Models/Users/UserUpdate`
- `Models/Users/UserSubmit`
- `Models/Users/UserDelete`
- `Models/Users/UserFind`
- `Models/Users/UserFilter`

- Sin excepción, todas las clases de datos de un objeto no tendrán funciones de ningún tipo.
- Con la finalidad de separar las funciones de acceso a datos de las clases de datos, todas las operaciones se guardan en un folder denominado `Handlers`, `Controllers` o `DataAccess`.
- Todas las clases de acceso a datos y sus funciones deben ser declaradas como `static` sin excepción.

## Solicitudes y Respuestas
Todas las funciones sin excepción (públicas y privadas) deben utilizar el modelo transaccional (para cada solicitud existe una respuesta).

- Existen dos tipos de solicitudes (`RequestEmpty` y `RequestObject`), compuestas por los mismos parámetros (`UserID`, `Token` y `Signature`) heredados de `RequestBase`. `RequestObject` posee una propiedad adicional denominada `Content` de tipo genérico.
- Existen dos tipos de respuestas (`ResponseEmpty` y `ResponseObject`), compuestas por los mismos parámetros (`CodeName`, `CodeNumber`, `ErrorNumber` y `Message`) heredados de `ResponseBase`. `ResponseObject` posee una propiedad adicional denominada `Result` de tipo genérico.

## Nomenclatura de Funciones
Todas las funciones de acceso a datos, sin excepción (públicas y privadas), deben ser nombradas en inglés y declaradas como `static`.

Todas las funciones sin excepción (públicas y privadas) deben escribirse usando **Upper Camel Case**: `Acción` o `AcciónObjeto`.

**Ejemplos:**
- Crear un usuario: `Insert`
- Actualizar un usuario: `Update`
- Eliminar un usuario: `Delete`
- Buscar un usuario por ID: `Find`
- Listar los usuarios: `List`
- Listar los usuarios pendientes: `ListPending`

## Tipos de Datos
Sin excepción, todos aquellos tipos de datos que no soportan `NULL` deben ser encapsulados en `Nullable`:
- `bool` => `bool?`
- `int` => `int?`
- `decimal` => `decimal?`

## Firma Electrónica
Todas las solicitudes sin excepción contienen la propiedad `Signature`, a la cual se le asigna el resultado del cálculo descrito a continuación para garantizar la autenticidad mediante `ApiKey` (que no viaja en la transacción):

**Proceso:**
1. Convertir el contenido de `UserID` a minúsculas y encapsularlo entre corchetes (`[userid]`).
2. Convertir el contenido de `Token` a minúsculas y encapsularlo entre corchetes (`[token]`).
3. Convertir el `ApiKey` a minúsculas y encapsularlo entre corchetes (`[apikey]`).
4. Concatenar los resultados de los pasos 1, 2 y 3.
5. Aplicar el algoritmo **SHA1** a la cadena resultante del paso 4.
6. Convertir a minúsculas el resultado del paso 5.
