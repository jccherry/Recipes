interface Props {
  text: string;
}

export function HandwrittenNote({ text }: Props) {
  return <span className="handwritten-note">{text}</span>;
}
