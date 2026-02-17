output "lambda_name" {
  value       = aws_lambda_function.api.function_name
  description = "Nombre de la función Lambda desplegada"
}

