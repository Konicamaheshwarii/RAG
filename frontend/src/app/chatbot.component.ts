import { Component } from '@angular/core';
import { ChatService } from './chat.service';

interface Message { sender: 'user' | 'bot'; text: string; }

@Component({
  selector: 'app-chatbot',
  templateUrl: './chatbot.component.html',
  styleUrls: ['./chatbot.component.css']
})
export class ChatbotComponent {
  messages: Message[] = [];
  question = ''; docId: string | null = null; loading = false;

  constructor(private chat: ChatService) {}

  onFileSelected(event: any) {
    const file = event.target.files[0];
    if (!file) return;
    this.chat.uploadPdf(file).subscribe({
      next: (res) => { this.docId = res.doc_id; this.messages.push({ sender: 'bot', text: '📄 PDF uploaded! Ask away.' }); },
      error: () => this.messages.push({ sender: 'bot', text: 'Upload failed.' })
    });
  }

sendMessage() {
  if (!this.question.trim() || !this.docId) return;
  const q = this.question;
  this.question = '';
  this.messages.push({ sender: 'user', text: q });
  this.loading = true;

  this.chat.askQuestion(this.docId, q).subscribe({
    next: (res) => {
      this.messages.push({ sender: 'bot', text: res.answer });
      this.loading = false;
    },
    error: () => {
      this.messages.push({ sender: 'bot', text: 'Error getting answer.' });
      this.loading = false;
    }
  });
}

}
