import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';

import { MessageService } from './message.service';

describe('MessageService', () => {
  let service: MessageService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(MessageService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('lists messages from /api/messages', () => {
    const messages = [
      {
        id: 1,
        text: 'hello',
        created_at: '2026-12-07T12:00:00Z',
        status: 'sent',
      },
    ];

    let actual: unknown;
    service.getMessages().subscribe((value) => {
      actual = value;
    });

    const request = httpMock.expectOne('http://localhost:8000/api/messages');
    expect(request.request.method).toBe('GET');
    request.flush(messages);

    expect(actual).toEqual(messages);
  });

  it('creates a message with POST /api/messages', () => {
    const created = {
      id: 2,
      text: 'new signal',
      created_at: '2026-12-07T12:01:00Z',
      status: 'sent',
    };

    let actual: unknown;
    service.createMessage({ text: 'new signal' }).subscribe((value) => {
      actual = value;
    });

    const request = httpMock.expectOne('http://localhost:8000/api/messages');
    expect(request.request.method).toBe('POST');
    expect(request.request.body).toEqual({ text: 'new signal' });
    request.flush(created);

    expect(actual).toEqual(created);
  });
});
