import api from './client'

export const gatewayApi = {
  providers() {
    return api.get('/mail-gateway/providers')
  },
  accounts() {
    return api.get('/mail-gateway/accounts')
  },
  addAccount(payload) {
    return api.post('/mail-gateway/accounts', payload)
  },
  updateAccount(id, payload) {
    return api.patch(`/mail-gateway/accounts/${id}`, payload)
  },
  removeAccount(id) {
    return api.delete(`/mail-gateway/accounts/${id}`)
  },
  testAccount(id) {
    return api.post(`/mail-gateway/accounts/${id}/test`)
  },
  syncAccount(id, folder = 'INBOX', limit = 100) {
    return api.post(`/mail-gateway/accounts/${id}/sync`, null, { params: { folder, limit } })
  },
  folders(id) {
    return api.get(`/mail-gateway/accounts/${id}/folders`)
  },
  messages(id, { folder = 'INBOX', limit = 50, offset = 0, q = '' } = {}) {
    return api.get(`/mail-gateway/accounts/${id}/messages`, { params: { folder, limit, offset, q } })
  },
  messageDetail(id) {
    return api.get(`/mail-gateway/messages/${id}`)
  },
  markRead(id, seen = true) {
    return api.post(`/mail-gateway/messages/${id}/read`, null, { params: { seen } })
  },
  markStarred(id, flagged = true) {
    return api.post(`/mail-gateway/messages/${id}/star`, null, { params: { flagged } })
  },
  deleteMessage(id) {
    return api.delete(`/mail-gateway/messages/${id}`)
  },
  archiveMessage(id, folder = 'Archive') {
    return api.post(`/mail-gateway/messages/${id}/archive`, null, { params: { folder } })
  },
  send(id, payload) {
    return api.post(`/mail-gateway/accounts/${id}/send`, payload)
  },
  getVacation(id) {
    return api.get(`/mail-gateway/accounts/${id}/vacation`)
  },
  setVacation(id, payload) {
    return api.put(`/mail-gateway/accounts/${id}/vacation`, payload)
  },
  getForwarding(id) {
    return api.get(`/mail-gateway/accounts/${id}/forwarding`)
  },
  setForwarding(id, payload) {
    return api.put(`/mail-gateway/accounts/${id}/forwarding`, payload)
  },
  changePassword(current_password, new_password) {
    return api.post('/account/change-password', { current_password, new_password })
  },
  sessions() {
    return api.get('/account/sessions')
  },
  revokeSession(key) {
    return api.delete(`/account/sessions/${key}`)
  },
  oauthUrl(provider, state = 'mail-app') {
    return api.get(`/mail-gateway/oauth/${provider}/url`, { params: { state } })
  },
  oauthCallback(provider, payload) {
    return api.post(`/mail-gateway/oauth/${provider}/callback`, payload)
  }
}
