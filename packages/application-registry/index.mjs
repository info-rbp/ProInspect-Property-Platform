// Technical route inventory only. Access classification is intended policy, not an implemented guard.
export const applications = Object.freeze([
  {
    "id": "public-website",
    "name": "Public Website",
    "hostname": "proinspect.system",
    "access": "public",
    "enabled": false
  },
  {
    "id": "admin-portal",
    "name": "Admin Portal",
    "hostname": "admin.proinspect.system",
    "access": "staff",
    "enabled": false
  },
  {
    "id": "client-portal",
    "name": "Client Portal",
    "hostname": "clients.proinspect.system",
    "access": "authenticated",
    "enabled": false
  },
  {
    "id": "tenant-portal",
    "name": "Tenant Portal",
    "hostname": "tenants.proinspect.system",
    "access": "authenticated",
    "enabled": false
  },
  {
    "id": "leasing-platform",
    "name": "Leasing Platform",
    "hostname": "leasing.proinspect.system",
    "access": "mixed",
    "enabled": false
  },
  {
    "id": "booking-portal",
    "name": "Booking Portal",
    "hostname": "bookings.proinspect.system",
    "access": "mixed",
    "enabled": false
  },
  {
    "id": "client-onboarding",
    "name": "Client Onboarding",
    "hostname": "onboarding.proinspect.system",
    "access": "mixed",
    "enabled": false
  }
].map(Object.freeze));

export const services = Object.freeze({
  api: "api.proinspect.system",
  identity: "auth.proinspect.system",
  frappe: "frappe.proinspect.system",
  signatures: "sign.proinspect.system"
});
