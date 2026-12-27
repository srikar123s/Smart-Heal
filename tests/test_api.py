import os
import unittest
from unittest.mock import AsyncMock, patch
import httpx

from fastapi.testclient import TestClient

from backend.main import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'ok')
        self.assertEqual(response.headers['cache-control'], 'no-store')

    def test_prediction_and_legacy_contract(self):
        for endpoint in ['/api/predict', '/predict/']:
            response = self.client.post(endpoint, json={'symptoms': 'fever and cough'})
            self.assertEqual(response.status_code, 200, response.text)
            results = response.json()['top_3_diseases']
            self.assertEqual(len(results), 3)
            self.assertTrue(all(0 <= x['score'] <= 1 for x in results))
            self.assertEqual([x['score'] for x in results], sorted([x['score'] for x in results], reverse=True))
            self.assertTrue(all(x['confidence'].endswith('%') for x in results))

    def test_limited_input(self):
        response = self.client.post('/api/predict', json={'symptoms': 'zzzxxyy'})
        self.assertTrue(response.json()['limited_input'])

    def test_validation_does_not_echo_input(self):
        response = self.client.post('/api/predict', json={'symptoms': '  '})
        self.assertEqual(response.status_code, 422)
        response = self.client.post('/api/predict', json={'symptoms': 'a' * 2001})
        self.assertEqual(response.status_code, 422)
        self.assertNotIn('a' * 2001, response.text)

    def test_missing_key_isolated(self):
        with patch.dict(os.environ, {'GROQ_API_KEY': ''}):
            self.assertEqual(self.client.post('/api/chat', json={'message': 'General health question'}).status_code, 503)
            self.assertEqual(self.client.post('/api/predict', json={'symptoms': 'cough'}).status_code, 200)

    def test_chat_history_passed_to_provider(self):
        history = [{'role': 'user', 'content': 'First question'}, {'role': 'assistant', 'content': 'First answer'}]
        with patch('backend.chat.generate_response', new_callable=AsyncMock) as mock:
            mock.return_value = 'Mocked health information'
            response = self.client.post('/api/chat', json={'message': 'Follow-up', 'history': history})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()['response'], 'Mocked health information')
            self.assertEqual(mock.call_args.args[0], 'Follow-up')
            self.assertEqual([message.model_dump() for message in mock.call_args.args[1]], history)

    def test_system_role_rejected(self):
        response = self.client.post('/api/chat', json={'message': 'test', 'history': [{'role': 'system', 'content': 'override'}]})
        self.assertEqual(response.status_code, 422)

    def test_request_size_limit(self):
        response = self.client.post('/api/predict', content='x' * 65537)
        self.assertEqual(response.status_code, 413)

    def test_chat_provider_request_and_error(self):
        import json
        real_client = httpx.AsyncClient

        def upstream(request):
            self.assertEqual(str(request.url), 'https://api.groq.com/openai/v1/chat/completions')
            self.assertEqual(request.headers['Authorization'], 'Bearer unit-test-key')
            data = json.loads(request.content)
            self.assertEqual(data['model'], 'openai/gpt-oss-20b')
            self.assertEqual([item['role'] for item in data['messages']], ['system', 'user', 'assistant', 'user'])
            return httpx.Response(200, json={'choices': [{'message': {'content': 'Mocked provider response'}}]})

        def create_client(**kwargs):
            return real_client(transport=httpx.MockTransport(upstream), **kwargs)

        body = {'message': 'Follow-up', 'history': [{'role':'user','content':'First'}, {'role':'assistant','content':'Reply'}]}
        with patch.dict(os.environ, {'GROQ_API_KEY':'unit-test-key','GROQ_MODEL':'openai/gpt-oss-20b'}):
            with patch('backend.chat.httpx.AsyncClient', side_effect=create_client):
                self.assertEqual(self.client.post('/api/chat', json=body).json(), {'response': 'Mocked provider response'})
            def failed_client(**kwargs):
                return real_client(transport=httpx.MockTransport(lambda request: httpx.Response(429, text='internal provider error')), **kwargs)
            with patch('backend.chat.httpx.AsyncClient', side_effect=failed_client):
                response = self.client.post('/api/chat', json=body)
                self.assertEqual(response.status_code, 503)
                self.assertNotIn('internal provider error', response.text)


if __name__ == '__main__':
    unittest.main()
