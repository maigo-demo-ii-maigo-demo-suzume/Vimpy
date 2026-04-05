import os, re, subprocess,sys

work_directory = os.path.dirname(os.path.abspath(__file__))
os.chdir(work_directory)

class Vimpy:
    """管理各种操作的类"""

    def __init__(self):
        self.cmds = ['help', 'op_fl', 'ch_ln', 'rep',
                     'w', 'q', 'wq', 'try_run','qe','crt_nl','dd']
        self.cmd_format = re.compile(r'(\w+)(\s)?(".+")?(\s)?(.+)?')
        self.operate_system = sys.platform
        self.active = True
        self.file_obj = None
        self.edit_status = True
        self.lines = []
        self.original_file_content = []
        self.filename = ''
        self.current_line = 0
        self.help_file = 'help_file.txt'
        self.encode = ''

    def run(self):
        """主程序"""
        print("Welcome to use vimpy")
        while self.active:
            cmd = input(">>")
            search_cmd = self.cmd_format.search(cmd)
            if search_cmd:
                # 获得用户的输入并将其传入处理命令的函数中
                cmds = search_cmd.groups()
                # 将命令格式化转移到了函数当中
                arguments = self._format_cmd([arg for arg in cmds])
                self._command_process(arguments)

    def _command_process(self, argus):
        """用于处理用户命令的辅助方法"""
        if len(argus) == 1:
            # 处理无参数命令
            if argus[0] == 'q':
                self.active = False
            elif argus[0] == 'w' and self.file_obj:
                self._write_file()
            elif argus[0] == 'wq' and self.file_obj:
                self._write_and_quit()
            elif argus[0] == 'help':
                self._print_help()
            elif argus[0] == 'qe':
                self.edit_status = False
            elif argus[0] == 'crt_nl' and self.file_obj:
                self.lines.append('')
            else:
                print("invalid command")
        elif len(argus) > 1:
            # 处理有参数命令
            if argus[0] == 'op_fl' and len(argus) >= 2:
                filename = argus[1]
                if len(argus) == 3:
                    self.encode = argus[2]
                else:
                    self.encode = self._confirm_encode()
                try:
                    self._open_file(filename)
                except FileNotFoundError:
                    print(f"{filename} doesn't exist.")
                else:
                    self._edit_file()
            elif argus[0] == 'ch_ln' and len(argus) == 2:
                if argus[1].isdecimal():
                    # 在输出中，行号以1开始，但在内存中，列表self.lines的下标是从0开始的
                    # 所以这里要对用户预备切换的行数进行-1处理
                    self._change_line(int(argus[1]) - 1)
            elif argus[0] == 'rep' and len(argus) == 3:
                self._replace_word(argus[1], argus[2])
            elif argus[0] == 'try_run' and len(argus) == 2:
                self._try_run(argus[1])
            elif argus[0] == 'dd' and len(argus) == 2:
                try:
                    del self.lines[int(argus[1]) - 1]
                except IndexError:
                    print("The row to be deleted is out of range")
                else:
                    if len(self.lines) == 1 or len(self.lines) == 0:
                        self.current_line = 1
                    else:
                        self.current_line = len(self.lines) - 1
            else:
                print("invalid command")

    def _write_file(self):
        """将编辑过的文本写入文件并保存"""
        self.file_obj.close()
        with open(self.filename,'w',encoding=self._confirm_encode()) as self.file_obj:
            for line in self.lines:
                self.file_obj.write(line)
        self.file_obj = open(self.filename,'r+')
        return

    def _write_and_quit(self):
        """保存编辑过的行并退出程序"""
        self.file_obj.close()
        with open(self.filename,'w',encoding=self._confirm_encode()) as self.file_obj:
            for line in self.lines:
                self.file_obj.write(line)
        self.active = False

    def _print_help(self):
        """打印帮助信息"""
        with open(self.help_file,encoding='utf-8') as f:
            help_msg = f.read()
        print(help_msg)
        return

    def _edit_file(self):
        """编辑文件的函数，在这里完成文件的内存内编辑操作"""
        while self.active and self.edit_status:
            if not self.lines:
                print("this file is empty now")
            else:
                line_number = 1
                print('------fellow are file context------')
                for line in self.lines:
                    print(f"line {line_number}:{line}")
                    line_number += 1
                print('-----------------------------------')
            current_line = self.current_line + 1
            edit_operate = input(f"current line:{current_line} > ")
            if edit_operate.startswith(":"):
                edit_operate = edit_operate.lstrip(":")
                search_command = self.cmd_format.search(edit_operate)
                if search_command:
                    cmd = self._format_cmd([c for c in search_command.groups()])
                    self._command_process(cmd)
                    continue
                else:
                    print("invalid command")
                    continue
            else:
                # 将输入视为预备写入文件的新内容
                self._change_line_content(self.current_line,edit_operate)
                self.current_line += 1

    def _change_line(self, change_to_line):
        """更换到指定的行。如果该行存在"""
        if change_to_line <= len(self.lines):
            self.current_line = change_to_line
        else:
            print('The desired row switch is out of range')

    def _replace_word(self, target, replace_word):
        """将self.lines中所有target全部更换为replace_word"""
        self.lines = [line.replace(target, replace_word) for line in self.lines]

    def _open_file(self, filename,mode='a+'):
        """以mode模式打开filename"""
        self.filename = filename
        try:
            self.file_obj = open(filename, mode,encoding=self.encode)
        except ValueError:
            print(f"invalid mode: {mode}")
        else:
            self.lines = [line for line in self.file_obj.readlines()]
            self.original_file_content = self.lines.copy()

    def _change_line_content(self,index,content):
        """将self.line中index所对应的内容替换为content
        若index超出self.line长度则新建一行并将其内容转成content"""
        if index < len(self.lines):
            self.lines.pop(index)
            self.lines.insert(index, '\n' + content)
        elif index == len(self.lines):
            try:
                self.lines[index] = content
            except IndexError:
                self.lines.append(content)

    def _confirm_encode(self):
        if self.operate_system == 'win32':
            return 'gbk'
        else:
            return 'utf-8'


    @staticmethod
    def _format_cmd(cmd):
        """将传入的cmd列表以无空格与None的列表的格式格式化，返回格式化后的列表"""
        while ' ' in cmd:
            cmd.remove(' ')
        while None in cmd:
            cmd.remove(None)
            # 对op_fl指令被错误传入的BUG进行了修补
        if cmd[0] == 'op_fl' and len(cmd) > 1 \
                and cmd[1].startswith('"') \
                and cmd[1].endswith('"'):
            cmd[1] = cmd[1].strip('"')
        return cmd

    @staticmethod
    def _try_run(need2run):
        """尝试用python运行need2run，need2run应当是.py文件"""
        if need2run.endswith('.py'):
            print("start run sub process...")
            print("------fellow is the outputs of sub process------")
            running = subprocess.Popen(['python', need2run])
            exit_code = running.wait()
            print('----------------sub process end----------------')
            print(f'exit code:{exit_code}')
        else:
            print("this file isn't .py file")


if __name__ == "__main__":
    vpy = Vimpy()
    vpy.run()
