# Madam Tusan — Backend Serverless

Backend multi-tenant 100% serverless en **AWS** (Serverless Framework, Python 3.11) para gestionar pedidos gastronómicos: menú, órdenes, personal operativo y entrega al cliente. Usa **EventBridge**, **Step Functions** (patrón *Wait for Callback with Task Token*), **API Gateway**, **DynamoDB** y **S3**, con integración multi-nube hacia **OCI Functions** para simular **Rappi**.

---

## Descripción

El diseño es **multi-tenant**: `tenant_id` es la clave de partición en las tablas, por lo que cada restaurante tiene aislados su menú, usuarios, sesiones, trabajadores y pedidos.

### Módulos

| Carpeta | Responsabilidad |
|---|---|
| `menu/` | Carta, precios, disponibilidad, borrado lógico e imágenes con *presigned URLs* de S3. |
| `ordenes/` | Creación de pedidos, eventos, orquestación, callbacks y notificación a Rappi. |
| `usuarios/` | Registro, login/logout con tokens UUID, perfil y *Lambda Authorizer*. |
| `trabajadores/` | Personal (`COCINERO`, `DESPACHADOR`, `REPARTIDOR`) y disponibilidad (`LIBRE` / `OCUPADO`). |
| `helpers.py` | Hash de contraseñas, sesiones, respuestas HTTP con CORS y validaciones. |

---

## Diagrama Arquitectura Solución 

<div align="center">
 
<img width="552" height="897" alt="Madam Tussan" src="https://github.com/user-attachments/assets/1391051b-f65a-4e8c-a9b0-48ff940d0173" />
 
</div>


| Componente | Rol |
|---|---|
| **API Gateway** | Endpoints REST públicos y protegidos (autorización con Lambda Authorizer). |
| **Lambda** | Lógica de negocio de todos los módulos. |
| **Step Functions** | Máquina de estados `FlujoPedidosStateMachine-${sls:stage}`. |
| **EventBridge** | Bus `default`, fuente `custom.madamtusan.pedidos`, eventos `PedidoCreado` y `PasoCompletado`. |
| **DynamoDB** | Persistencia en modo `PAY_PER_REQUEST`. |
| **S3** | Imágenes de platos, subidas directo desde el cliente. |
| **OCI Functions** | Simulador de Rappi (`us-chicago-1`). |


### Tablas DynamoDB

| Tabla | Partition Key | Sort Key |
|---|---|---|
| `${sls:stage}-t-menu` | `tenant_id` | `uuid` |
| `${sls:stage}-t-pedidos` | `tenant_id` | `pedido_id` |
| `${sls:stage}-t-trabajadores` | `tenant_id` | `trabajador_id` |
| `${sls:stage}-usuarios` | `tenant_id` | `email` |
| `${sls:stage}-sesiones` | `token` | — |

---

## Flujo de pedidos

1. `crear_pedido` emite `PedidoCreado` en EventBridge, lo que inicia la máquina de estados.
2. **Stock:** `validar_stock_pedido`. Sin stock, el pedido pasa a `RECHAZADO_SIN_STOCK` y el flujo termina con error.
3. **Cocina:** se busca un `COCINERO` libre (reintenta cada 15 s) y se espera su confirmación. En paralelo se imprime la comanda.
4. **Empaque:** igual, con un `DESPACHADOR`.
5. **Reparto:** igual, con un `REPARTIDOR`.
6. **Recepción:** el flujo espera la confirmación del cliente y termina en `PedidoProcesadoConExito`.

Si el pedido viene de Rappi (`origen: "RAPPI"`), en cada etapa se llama a `notificar_rappi` con los estados `EN_PREPARACION`, `EMPACADO`, `EN_CAMINO` y `ENTREGADO`.

### Wait for Callback with Task Token

En cada tarea humana, `asignar_tarea` guarda el `Task Token` en el pedido (`ESPERANDO_<PASO>`) y la ejecución queda en pausa sin costo de cómputo. Al completarse la etapa con `PUT /pedidos/{pedido_id}/tareas/completar`, `completar_tarea` llama a `send_task_success`, libera al trabajador y emite `PasoCompletado`.

---

## Integración con Rappi (OCI Functions)

- **Entrada:** una función en OCI envía `POST /pedidos` a API Gateway con `origen: "RAPPI"` y el `tenant_id`, entrando al mismo flujo que los pedidos web.
- **Salida:** `notificar_rappi` reporta cada cambio de estado a la API externa usando las variables `RAPPI_API_URL` y `RAPPI_API_KEY`.

---


---

## Despliegue

```bash
npm install
serverless deploy --stage dev
```

---
