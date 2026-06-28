import { render, fireEvent, screen, waitFor, cleanup } from '@testing-library/svelte';
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import Page from './+page.svelte';

const mockNewPlot = vi.fn();
vi.mock('plotly.js-dist-min', () => ({
  default: { newPlot: mockNewPlot },
  newPlot: mockNewPlot
}));

describe('Main +page.svelte', () => {
    beforeEach(() => {
        mockNewPlot.mockClear();
    });

    afterEach(() => {
        cleanup();
    });

    it('should render the chat interface', () => {
        render(Page);
        expect(screen.getByPlaceholderText('Write a message...')).toBeInTheDocument();
    });

    it('should render the plot container without error and call the mocked plot', async () => {
        render(Page);

        expect(screen.getByText('Plots created by DataGator:')).toBeInTheDocument();

        await waitFor(() => {
            expect(mockNewPlot).toHaveBeenCalled();
        });
    });

    it('should check whether the thinking indicator appears and disappears at the correct time', async () => {
        let resolveFetch: any;
        const fetchPromise = new Promise(resolve => {
            resolveFetch = resolve;
        });

        const fetchMock = vi.fn().mockReturnValue(fetchPromise);

        vi.stubGlobal('fetch', fetchMock);

        render(Page);

        expect(screen.queryByText('DataGator is thinking...')).not.toBeInTheDocument();

        const textarea = screen.getByPlaceholderText('Write a message...');
        await fireEvent.input(textarea, { target: { value: 'Hello' } });
        const sendButton = screen.getByTestId('send-button');
        await fireEvent.click(sendButton!);

        expect(screen.getByText('DataGator is thinking...')).toBeInTheDocument();

        resolveFetch({
            ok: true,
            json: async () => ({ sender: 'orchestrator', text: 'Hi!' })
        });

        await waitFor(() => {
            expect(screen.queryByText('DataGator is thinking...')).not.toBeInTheDocument();
        });
    });

    it('should clear input field and invoke fetch when send button in input field is clicked', async () => {
        const fetchMock = vi.fn().mockResolvedValue({
            ok: true,
            json: async () => ({ sender: 'orchestrator', text: 'Response message' })
        });
        vi.stubGlobal('fetch', fetchMock);

        render(Page);

        fetchMock.mockClear();

        const textarea = screen.getByPlaceholderText('Write a message...');
        await fireEvent.input(textarea, { target: { value: 'Click test' } });
        expect(textarea).toHaveValue('Click test');

        const sendButton = screen.getByTestId('send-button');
        await fireEvent.click(sendButton!);

        expect(fetchMock).toHaveBeenCalledTimes(1);

        expect(textarea).toHaveValue('');
    });

    it('should add both the user message and LLM response to the chat history', async () => {
        const fetchMock = vi.fn().mockResolvedValue({
            ok: true,
            json: async () => ({ sender: 'orchestrator', text: 'Hi, how can I help you?' })
        });
        vi.stubGlobal('fetch', fetchMock);

        render(Page);

        const textarea = screen.getByPlaceholderText('Write a message...');
        await fireEvent.input(textarea, { target: { value: 'User question' } });
        const sendButton = screen.getByTestId('send-button');
        await fireEvent.click(sendButton!);

        expect(screen.getByText('User question')).toBeInTheDocument();

        await waitFor(() => {
            expect(screen.getByText('Hi, how can I help you?')).toBeInTheDocument();
        });
    });
});