output "bucket_names" {
  value = { for label, bucket in google_storage_bucket.samples : label => bucket.name }
}

output "reader_emails" {
  value = { for label, account in google_service_account.reader : label => account.email }
}
