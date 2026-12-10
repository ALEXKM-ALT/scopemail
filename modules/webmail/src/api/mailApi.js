import api from './client'

export const mailApi = {
  send(payload) {
    return api.post('/mail/send', payload)
  },
  queue(params = {}) {
    return api.get('/mail/queue', { params: { status: 'all', ...params } })
  },
  queueLength() {
    return api.get('/mail/queue/length')
  },
  serverStatus() {
    return api.get('/server/status')
  }
}
