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
        // tests has to mock a response with chart data, other wise currentPlot never renders and test fails
        const f = vi.fn().mockResolvedValue({
            ok: true,
            json: async () => ({ sender: 'orchestrator', 
                text: '', 
                chart: {
                    data: [{ x: [1, 2, 3], y: [4, 5, 6],  type: 'bar' }],
                    layout: { title: 'Test Plot' }
                }
            })
        });
        vi.stubGlobal('fetch', f);
        render(Page);

        const textarea = screen.getByPlaceholderText('Write a message...');
        await fireEvent.input(textarea, { target: { value: 'show me a chart' } });
        const sendButton = screen.getByTestId('send-button');
        await fireEvent.click(sendButton!);

        await waitFor(() => {
            expect(mockNewPlot).toHaveBeenCalled();
        });
    });

    it('should check whether the thinking indicator appears and disappears at the correct time', async () => {
        /*we have to make a manual promise so we can resolve it later. 
        Until the promise is result, it stays pending so the thinking indicator can be checked
        */ 
        let resolveFetch: any;
        const fetchPromise = new Promise(resolve => {
            resolveFetch = resolve;
        });

        const f = vi.fn().mockReturnValue(fetchPromise);

        vi.stubGlobal('fetch', f);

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

        // after the resolve the thinking indicator should disappear again!

        await waitFor(() => {
            expect(screen.queryByText('DataGator is thinking...')).not.toBeInTheDocument();
        });
    });

    it('should clear input field and invoke fetch when send button in input field is clicked', async () => {
        const f = vi.fn().mockResolvedValue({
            ok: true,
            json: async () => ({ sender: 'orchestrator', text: 'Response message' })
        });
        vi.stubGlobal('fetch', f);

        render(Page);

        f.mockClear();

        const textarea = screen.getByPlaceholderText('Write a message...');
        await fireEvent.input(textarea, { target: { value: 'Click test' } });
        expect(textarea).toHaveValue('Click test');

        const sendButton = screen.getByTestId('send-button');
        await fireEvent.click(sendButton!);

        expect(f).toHaveBeenCalledTimes(1);

        expect(textarea).toHaveValue('');
    });

    it('should add both the user message and LLM response to the chat history', async () => {
        const f = vi.fn().mockResolvedValue({
            ok: true,
            json: async () => ({ sender: 'orchestrator', text: 'Hi, how can I help you?' })
        });
        vi.stubGlobal('fetch', f);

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