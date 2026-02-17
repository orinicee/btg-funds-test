variable "aws_region" {
  description = "Región AWS donde se desplegarán los recursos"
  type        = string
  default     = "us-east-1"
}

variable "stage" {
  description = "Stage/entorno de despliegue (dev, prod, etc.)"
  type        = string
  default     = "dev"
}

variable "service_name" {
  description = "Nombre base del servicio (debe coincidir con serverless.yml si quieres compartir la misma tabla)"
  type        = string
  default     = "btg-pactual-funds"
}

variable "lambda_package" {
  description = "Ruta al archivo ZIP con el código de la Lambda y sus dependencias (compatible con AWS Lambda)"
  type        = string
}

variable "jwt_secret" {
  description = "Secreto JWT para firmar los tokens en producción"
  type        = string
  sensitive   = true
}

