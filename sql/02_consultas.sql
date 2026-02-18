-- Clientes que tienen inscrito algún producto disponible solo en las sucursales que visitan

SELECT DISTINCT
    c.nombre,
    c.apellidos
FROM btg_pactual.Cliente c
INNER JOIN btg_pactual.Inscripcion i
    ON i.idCliente = c.id
WHERE EXISTS (
    SELECT 1
    FROM btg_pactual.Disponibilidad d0
    WHERE d0.idProducto = i.idProducto
)
AND NOT EXISTS (
    SELECT 1
    FROM btg_pactual.Disponibilidad d
    WHERE d.idProducto = i.idProducto
      AND NOT EXISTS (
          SELECT 1
          FROM btg_pactual.Visitan v
          WHERE v.idCliente = c.id
            AND v.idSucursal = d.idSucursal
      )
);
