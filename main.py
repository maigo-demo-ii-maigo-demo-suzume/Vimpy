import os, re, subprocess,sys

work_directory = os.path.dirname(os.path.abspath(__file__))
os.chdir(work_directory)

class Vimpy:
    """管理各种操作的类"""

    def __init__(self):
        self.cmds = ['help', 'op_fl', 'ch_ln', 'rep',
                     'w', 'q', 'wq', 'try_run','qe',
                     'wqe','crt_nl','dd','add_ln']
        self.cmd_format = re.compile(r'(\w+)(\s)?(".+")?(\s)?(.+)?')
        self.operate_system = sys.platform
        self.active = True
        self.file_obj = None
        self.edit_status = True
        self.saved = False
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
            self._process_single_cmd(argus)
        elif len(argus) > 1:
            self._process_multiple_cmd(argus)

    def _process_single_cmd(self,argus):
        """处理单参数命令"""
        if argus[0] == 'q':
            choice = self._confirm_exit()
            if choice:
                if self.file_obj:
                    self.file_obj.close()
                self.active = False
        elif argus[0] == 'w' and self.file_obj:
            self._write_file()
        elif argus[0] == 'wq' and self.file_obj:
            self._write_and_quit()
        elif argus[0] == 'help':
            self._print_help()
        elif argus[0] == 'qe':
            choice = self._confirm_exit()
            if choice:
                self.edit_status = False
        elif argus[0] == 'crt_nl' and self.file_obj:
            self.lines.append('')
        elif argus[0] == 'wqe':
            self._write_and_quit_edit()
        else:
            print("invalid command")

    def _process_multiple_cmd(self,argus):
        """处理多参数命令"""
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
                print(f"Will create a new file as {filename}")
                self._open_file(filename, 'w+')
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
        elif argus[0] == 'try_run' and len(argus) > 2:
            self._try_run(argus[1],argus[2:])
        elif argus[0] == 'dd' and len(argus) == 2:
            self._delete_line(int(argus[1]) - 1)
        elif argus[0] == 'add_ln' and len(argus) == 2:
            self._add_line(int(argus[1]) - 1)
        else:
            print("invalid command")

    def _delete_line(self,ready2delete):
        """删除self.lines中预备删除的行"""
        try:
            del self.lines[ready2delete]
        except IndexError:
            print("The row to be deleted is out of range")
        else:
            if len(self.lines) == 1 or len(self.lines) == 0:
                self.current_line = 1
            else:
                self.current_line = len(self.lines) - 1

    def _write_file(self):
        """将编辑过的文本写入文件并保存"""
        self.file_obj.close()
        with open(self.filename,'w',encoding=self._confirm_encode()) as self.file_obj:
            for line in self.lines:
                if '\n' in line:
                    self.file_obj.write(line)
                else:
                    self.file_obj.write(line + '\n')
        self.saved = True
        self.file_obj = open(self.filename,'r+')
        return

    def _write_and_quit(self):
        """保存编辑过的行并退出程序"""
        self.file_obj.close()
        with open(self.filename,'w',encoding=self._confirm_encode()) as self.file_obj:
            for line in self.lines:
                if line.endswith('\n'):
                    self.file_obj.write(line)
                else:
                    self.file_obj.write(line + '\n')
        self.saved = True
        self.active = False

    def _write_and_quit_edit(self):
        """将编辑内容写入文件并退出编辑模式"""
        self.file_obj.close()
        with open(self.filename,'w',encoding=self._confirm_encode()) as self.file_obj:
            for line in self.lines:
                if '\n' in line:
                    self.file_obj.write(line)
                else:
                    self.file_obj.write(line + '\n')
        self.saved = True
        self.edit_status = False

    def _print_help(self):
        """打印帮助信息"""
        with open(self.help_file,encoding='utf-8') as f:
            help_msg = f.read()
        print(help_msg)
        return

    def _edit_file(self):
        """编辑文件的函数，在这里完成文件的内存内编辑操作"""
        self.edit_status = True
        while self.active and self.edit_status:
            if not self.lines:
                print("this file is empty now")
            else:
                line_number = 1
                print('------fellow are file context------')
                for line in self.lines:
                    print_msg = f"line {line_number}:{line}"
                    if not print_msg.endswith('\n'):
                        print_msg += '\n'
                    print(print_msg,end='')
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

    def _open_file(self, filename,mode='r+'):
        """以mode模式打开filename"""
        self.filename = filename
        try:
            self.file_obj = open(filename, mode,encoding=self.encode)
        except ValueError:
            print(f"invalid mode: {mode}")
        else:
            while True:
                line = self.file_obj.readline()
                if not line:
                    break
                self.lines.append(line)
            self.original_file_content = self.lines.copy()

    def _change_line_content(self,index,content):
        """将self.line中index所对应的内容替换为content
        若index超出self.line长度则新建一行并将其内容转成content"""
        if index < len(self.lines):
            self.lines.pop(index)
            self.lines.insert(index,content)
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

    def _confirm_exit(self):
        """确认是否在未保存改动的情况下退出程序"""
        if not self.saved and self.lines != self.original_file_content:
            print("Do you want leave without save your edit?")
            confirm = input("yes or no(default is yes): ").lower()
            while True:
                if not confirm or confirm == 'yes':
                    return True
                elif confirm == 'no':
                    return False
                else:
                    print("Invalid selection")
        else:
            return True

    def _add_line(self,add2):
        """在self.lines特定的位置加入一个空行"""
        try:
            self.lines.insert(add2,'')
        except IndexError:
            print("The position to be added is out of range")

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
    def _try_run(need2run,argus=None):
        open_list = ['python',need2run]
        if argus:
            for argument in argus:
                open_list.append(argument)
        """尝试用python运行need2run，need2run应当是.py文件"""
        if need2run.endswith('.py'):
            print("start run sub process...")
            print("------fellow is the outputs of sub process------")
            running = subprocess.Popen(open_list)
            exit_code = running.wait()
            print('------------------------------------------------')
            print(f'exit code:{exit_code}')
        else:
            print("this file isn't .py file")


if __name__ == "__main__":
    vpy = Vimpy()
    vpy.run()
