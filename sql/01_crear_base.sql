-- BTG Pactual - Script de Estructura (PostgreSQL)
-- Esquema y tablas para la base de datos BTG

CREATE SCHEMA IF NOT EXISTS btg_pactual;

CREATE TABLE btg_pactual.Cliente (
    id       INTEGER      NOT NULL,
    nombre   VARCHAR(255) NOT NULL,
    apellidos VARCHAR(255) NOT NULL,
    ciudad   VARCHAR(255) NOT NULL,
    CONSTRAINT pk_cliente PRIMARY KEY (id)
);

CREATE TABLE btg_pactual.Sucursal (
    id     INTEGER      NOT NULL,
    nombre VARCHAR(255) NOT NULL,
    ciudad VARCHAR(255) NOT NULL,
    CONSTRAINT pk_sucursal PRIMARY KEY (id)
);

CREATE TABLE btg_pactual.Producto (
    id            INTEGER      NOT NULL,
    nombre        VARCHAR(255) NOT NULL,
    tipoProducto  VARCHAR(255) NOT NULL,
    CONSTRAINT pk_producto PRIMARY KEY (id)
);

CREATE TABLE btg_pactual.Inscripcion (
    idProducto INTEGER NOT NULL,
    idCliente  INTEGER NOT NULL,
    CONSTRAINT pk_inscripcion PRIMARY KEY (idProducto, idCliente),
    CONSTRAINT fk_inscripcion_producto FOREIGN KEY (idProducto)
        REFERENCES btg_pactual.Producto (id),
    CONSTRAINT fk_inscripcion_cliente FOREIGN KEY (idCliente)
        REFERENCES btg_pactual.Cliente (id)
);

CREATE TABLE btg_pactual.Disponibilidad (
    idSucursal INTEGER NOT NULL,
    idProducto INTEGER NOT NULL,
    CONSTRAINT pk_disponibilidad PRIMARY KEY (idSucursal, idProducto),
    CONSTRAINT fk_disponibilidad_sucursal FOREIGN KEY (idSucursal)
        REFERENCES btg_pactual.Sucursal (id),
    CONSTRAINT fk_disponibilidad_producto FOREIGN KEY (idProducto)
        REFERENCES btg_pactual.Producto (id)
);

CREATE TABLE btg_pactual.Visitan (
    idSucursal  INTEGER NOT NULL,
    idCliente   INTEGER NOT NULL,
    fechaVisita DATE    NOT NULL,
    CONSTRAINT pk_visitan PRIMARY KEY (idSucursal, idCliente, fechaVisita),
    CONSTRAINT fk_visitan_sucursal FOREIGN KEY (idSucursal)
        REFERENCES btg_pactual.Sucursal (id),
    CONSTRAINT fk_visitan_cliente FOREIGN KEY (idCliente)
        REFERENCES btg_pactual.Cliente (id)
);

COMMENT ON SCHEMA btg_pactual IS 'Esquema BTG Pactual - Prueba técnica Back End';
COMMENT ON TABLE btg_pactual.Cliente IS 'Clientes del banco';
COMMENT ON TABLE btg_pactual.Sucursal IS 'Sucursales';
COMMENT ON TABLE btg_pactual.Producto IS 'Productos ofrecidos (no todas las sucursales ofrecen los mismos)';
COMMENT ON TABLE btg_pactual.Inscripcion IS 'Productos en los que está inscrito cada cliente';
COMMENT ON TABLE btg_pactual.Disponibilidad IS 'Productos disponibles por sucursal';
COMMENT ON TABLE btg_pactual.Visitan IS 'Visitas de clientes a sucursales con fecha';
