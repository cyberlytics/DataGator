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
        vi.unstubAllGlobals();
        vi.restoreAllMocks();
    });

    it('should render without error', () => {
        const { container } = render(Page);

        expect(container).toBeDefined();
        const textarea = container.querySelector('textarea');
        expect(textarea).not.toBeNull();
    });

    it('should render the plot container without error and call the mocked plot', async () => {
        render(Page);

        expect(screen.getByText('Plotly Plots')).toBeInTheDocument();

        await waitFor(() => {
            expect(mockNewPlot).toHaveBeenCalled();
        });
    });

    it('should check whether the thinking indicator appears and disappears at the correct time', async () => {
        const { promise: fetchPromise, resolve: resolveFetch } = Promise.withResolvers<any>();

        const fetchMock = vi.fn().mockReturnValue(fetchPromise);
        vi.stubGlobal('fetch', fetchMock);

        render(Page);

        expect(screen.queryByText('DataGator is thinking...')).not.toBeInTheDocument();

        const textarea = screen.getByPlaceholderText('Write a message...');
        await fireEvent.input(textarea, { target: { value: 'Hello' } });
        const sendButton = screen.getByText('➤');
        await fireEvent.click(sendButton);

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

        const textarea = screen.getByPlaceholderText('Write a message...') as HTMLTextAreaElement;
        await fireEvent.input(textarea, { target: { value: 'Click test' } });
        expect(textarea.value).toBe('Click test');

        const sendButton = screen.getByText('➤');
        await fireEvent.click(sendButton);

        expect(fetchMock).toHaveBeenCalledTimes(1);

        expect(textarea.value).toBe('');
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
        const sendButton = screen.getByText('➤');
        await fireEvent.click(sendButton);

        expect(screen.getByText('User question')).toBeInTheDocument();

        await waitFor(() => {
            expect(screen.getByText('Hi, how can I help you?')).toBeInTheDocument();
        });
    });
});